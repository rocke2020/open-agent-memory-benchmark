"""Native OAM ViDoRe workflow behind the public precheck and run scripts."""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import time
from pathlib import Path
from typing import Any
from uuid import uuid4

import httpx
import tiktoken

from oamb.artifacts.atomic import atomic_replace_bytes, atomic_write_bytes, sha256_file
from oamb.contracts.ids import canonical_sha256
from oamb.memory_systems.oam import OAMAdapter
from oamb.reporting.run_config import checkout_provenance, resource_run_config
from oamb.runtime.provider_env import load_t10_provider_environment
from oamb.workloads import vidore

ENV_KEYS = frozenset({"OAMB_OAM_BASE_URL", "OAMB_OAM_ROOT_KEY"})


def _read(path: Path) -> Any:
    return json.loads(path.read_bytes())


def _json_bytes(body: Any) -> bytes:
    return json.dumps(body, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()


def _save(path: Path, body: Any) -> None:
    atomic_write_bytes(path, _json_bytes(body))


def _adapter(http: httpx.Client, env_file: Path, root: Path) -> tuple[OAMAdapter, str]:
    env = {**load_t10_provider_environment(env_file, expected_keys=ENV_KEYS), **os.environ}
    if any(not env.get(k) or env[k].startswith("change-me") for k in ENV_KEYS):
        raise ValueError("configure OAMB_OAM_BASE_URL and OAMB_OAM_ROOT_KEY")

    def record(kind: str, body: Any) -> None:
        _save(root / "raw" / f"{time.time_ns()}-{kind}-{uuid4().hex[:8]}.json", body)

    return OAMAdapter(http, env["OAMB_OAM_BASE_URL"], record), env["OAMB_OAM_ROOT_KEY"]


def precheck(
    adapter: OAMAdapter,
    root: Path,
    track: vidore.Track,
    query_limit: int | None,
) -> None:
    root.mkdir(parents=True, mode=0o700)
    capabilities = adapter.preflight()
    inputs = root / "inputs"
    suite = vidore.prepare(*vidore.download(track), track, inputs, query_limit)
    limits = capabilities["limits"]
    maximum_bytes = min(limits["resource"]["max_bytes"], limits["api"]["max_request_bytes"])
    if (
        max((inputs / resource.path).stat().st_size for resource in suite.resources)
        >= maximum_bytes
    ):
        raise ValueError("ViDoRe input exceeds OAM upload limits")
    if (
        track == "pdf"
        and max(len(r.page_ids) for r in suite.resources) > limits["resource"]["max_pdf_pages"]
    ):
        raise ValueError(
            "ViDoRe PDF exceeds resource.max_pdf_pages; configure the isolated OAM runtime"
        )
    _save(
        root / "plan.json",
        {
            "dataset": "vidore-v3-hr",
            **checkout_provenance(),
            "corpus_revision": vidore.CORPUS_REV,
            "labels_revision": vidore.LABELS_REV,
            "track": track,
            "user_id": f"oamb-vidore-{track}-{uuid4().hex}",
            "oam_base_url": adapter.base_url,
            "capabilities": capabilities,
            "recall": {"level": "fast", "context_max_tokens": vidore.CONTEXT_TOKENS},
            "input_hashes": {r.path: sha256_file(inputs / r.path) for r in suite.resources},
            "suite": suite.model_dump(mode="json"),
        },
    )


def run(adapter: OAMAdapter, root_key: str, root: Path, *, resume: bool) -> dict[str, Any]:
    plan = _read(root / "plan.json")
    if plan.get("oam_base_url") != adapter.base_url:
        raise ValueError(
            "OAM endpoint changed after Resources precheck; use a fresh output directory"
        )
    suite = vidore.Suite.model_validate(plan["suite"])
    settings = plan["recall"]
    if settings != {"level": "fast", "context_max_tokens": vidore.CONTEXT_TOKENS}:
        raise ValueError("Resources recall settings changed after precheck")
    cap = settings["context_max_tokens"]
    capabilities = adapter.preflight()
    for field in ("config_sha256", "index_generation_id"):
        if capabilities[field] != plan["capabilities"][field]:
            raise ValueError(f"OAM {field} changed after Resources precheck")
    for resource in suite.resources:
        if sha256_file(_input_path(root, resource)) != plan["input_hashes"][resource.path]:
            raise ValueError("prepared ViDoRe input changed after precheck")

    user = plan["user_id"]
    key_path = root / "user.key"
    if key_path.exists() and not resume:
        raise ValueError("Resources run already started; use --resume")
    if not key_path.exists():
        atomic_write_bytes(key_path, adapter.create_owner(user, root_key).encode())
    key = key_path.read_text()
    track: vidore.Track = plan["track"]
    operations = [_index(adapter, user, key, root, r, track) for r in suite.resources]
    page_ids = {r.id: r.page_ids for r in suite.resources}
    generation = capabilities["index_generation_id"]
    encoding = tiktoken.get_encoding("o200k_base")
    rows = []
    for query in suite.queries:
        target = root / "results" / f"{canonical_sha256(query.id)}.json"
        if target.exists():
            row = _read(target)
            if any(row.get(name) != value for name, value in query.model_dump().items()):
                raise ValueError("saved ViDoRe result does not match its planned query and qrels")
            rows.append(row)
            continue
        started = time.monotonic()
        recall = adapter.recall(
            user,
            key,
            query.text,
            settings["level"],
            generation,
            None,
            context_max_tokens=cap,
        )
        seconds = time.monotonic() - started
        tokens = len(encoding.encode_ordinary(recall["context"]))
        if tokens != recall.get("context_tokens") or tokens > cap:
            raise ValueError("OAM context token count disagrees with the saved context or cap")
        ranking = vidore.ranked_pages(recall["items"], page_ids, track)
        row = {
            **query.model_dump(mode="json"),
            "ranked_page_ids": ranking,
            **vidore.score(ranking, query.qrels),
            "retrieval_seconds": seconds,
            "context_tokens": tokens,
            "recall": recall,
        }
        _save(target, row)
        rows.append(row)

    latencies = sorted(row["retrieval_seconds"] for row in rows)
    summary = {
        "dataset": plan["dataset"],
        "track": track,
        "queries_scored": len(rows),
        "total_queries": suite.total_queries,
        "diagnostic": (
            len(rows) != vidore.HR_ENGLISH_QUERIES or suite.corpus_pages != vidore.HR_CORPUS_PAGES
        ),
        "corpus_pages": suite.corpus_pages,
        "indexed_resources": len(operations),
        "blank_markdown_pages": suite.blank_markdown_pages,
        "missing_pdf_pages": suite.missing_pdf_pages,
        "context_cap_tokens": cap,
        "mean_context_tokens": statistics.mean(row["context_tokens"] for row in rows),
        "ndcg@10": statistics.mean(row["ndcg@10"] for row in rows),
        "recall@10": statistics.mean(row["recall@10"] for row in rows),
        "median_retrieval_seconds": statistics.median(latencies),
        "p95_retrieval_seconds": latencies[math.ceil(0.95 * len(latencies)) - 1],
        "sum_indexing_seconds": sum(operation["elapsed_seconds"] for operation in operations),
        "generation_usage": _usage(operations, "usage"),
        "embedding_usage": _usage(operations, "embedding_usage"),
    }
    atomic_replace_bytes(root / "run-config.json", _json_bytes(resource_run_config(plan, summary)))
    atomic_replace_bytes(root / "summary.json", _json_bytes(summary))
    return summary


def _usage(operations: list[dict[str, Any]], field: str) -> dict[str, Any]:
    rows = [operation.get(field, {}) for operation in operations]
    return {
        "complete_resources": sum(row.get("coverage") == "complete" for row in rows),
        **{
            name: sum(values) if all(type(value) is int for value in values) else None
            for name in ("input_tokens", "output_tokens", "total_tokens", "reasoning_tokens")
            if (values := [row.get(name) for row in rows])
        },
    }


def _input_path(root: Path, resource: vidore.Resource) -> Path:
    if Path(resource.path).name != resource.path:
        raise ValueError("invalid prepared Resource filename")
    return root / "inputs" / resource.path


def _index(
    adapter: OAMAdapter,
    user: str,
    key: str,
    root: Path,
    resource: vidore.Resource,
    track: vidore.Track,
) -> dict[str, Any]:
    receipt_dir = root / "indexing" / canonical_sha256(resource.id)
    completed = receipt_dir / "ready.json"
    if completed.exists():
        result: dict[str, Any] = _read(completed)
        return result
    accepted = receipt_dir / "accepted.json"
    started = time.time()
    if accepted.exists():
        receipt = _read(accepted)
    else:
        path = _input_path(root, resource)
        receipt = adapter.retain_resource(
            user,
            key,
            resource.id,
            path.name,
            path.read_bytes(),
            pdf=track == "pdf",
        )
        receipt["submitted_at"] = started
        _save(accepted, receipt)
    if receipt.get("source_id") != resource.id or receipt.get("revision") != 1:
        raise ValueError("unexpected OAM accepted Resource identity")
    result = adapter.wait_operation(user, key, receipt["operation_id"])
    if (
        result.get("source_id") != resource.id
        or result.get("revision") != 1
        or result.get("operation_id") != receipt["operation_id"]
        or result.get("readiness", {}).get("source_searchable") is not True
        or result.get("stage_state", {}).get("parse_coverage") != "complete"
        or result["stage_state"].get("abstract_state") != "current"
    ):
        raise ValueError("OAM Resource operation lacks complete searchable coverage")
    result["elapsed_seconds"] = max(0, time.time() - receipt["submitted_at"])
    _save(completed, result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("precheck")
    check.add_argument("--track", choices=("markdown", "pdf"), required=True)
    check.add_argument("--query-limit", type=int)
    check.add_argument("--output", type=Path, required=True)
    execute = commands.add_parser("run")
    execute.add_argument("output", type=Path)
    execute.add_argument("--resume", action="store_true")
    for command in (check, execute):
        command.add_argument("--env-file", type=Path, required=True)
    args = parser.parse_args()
    try:
        with httpx.Client(timeout=60, trust_env=False) as http:
            adapter, root_key = _adapter(http, args.env_file, args.output)
            if args.command == "precheck":
                precheck(adapter, args.output, args.track, args.query_limit)
                print(args.output / "plan.json")
            else:
                print(json.dumps(run(adapter, root_key, args.output, resume=args.resume), indent=2))
    except (ValueError, OSError, httpx.HTTPError) as error:
        parser.exit(1, f"Resources: {error}\n")


if __name__ == "__main__":
    main()
