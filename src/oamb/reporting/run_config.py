"""Public run metadata derived from saved plans and receipts."""

from __future__ import annotations

import json
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any


def checkout_provenance() -> dict[str, str | bool | None]:
    root = Path(__file__).resolve().parents[3]
    provenance: dict[str, str | bool | None] = {
        "oamb_revision": None,
        "oamb_checkout_dirty": None,
    }
    if not (root / ".git").exists():
        return provenance
    try:
        head = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if head.returncode == 0:
            provenance["oamb_revision"] = head.stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain=v1", "--untracked-files=normal"],
            cwd=root,
            capture_output=True,
            timeout=5,
            check=False,
        )
        if status.returncode == 0:
            provenance["oamb_checkout_dirty"] = bool(status.stdout)
    except (OSError, subprocess.TimeoutExpired):
        pass
    return provenance


def _fields(source: dict[str, Any], *keys: str) -> dict[str, Any]:
    return {key: source[key] for key in keys if key in source}


def _recall_settings(config: dict[str, Any], level: str) -> dict[str, Any]:
    search = config.get("search", {})
    return {
        "level": level,
        **_fields(
            search, "rrf_k", "lexical_ranking", "lexical_ranker", "resource_document_guidance"
        ),
        **_fields(
            search.get(level, {}),
            "context_max_tokens",
            "channel_candidates",
            "fused_candidates",
            "rerank_candidates",
            "entity_semantic_graph",
            "temporal_nodes",
            "source_seed_results",
            "max_results",
        ),
        "deadline_seconds": config.get("recall", {}).get(f"{level}_deadline_seconds"),
        "include_chunks": True,
        "allow_partial": False,
        "context_counter": "o200k_base.encode_ordinary",
    }


def _identity(plan: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "oamb_revision": plan.get("oamb_revision"),
        "oamb_checkout_dirty": plan.get("oamb_checkout_dirty"),
        "oam_revision": plan.get("oam_revision"),
        **_fields(plan["capabilities"], "contract_version", "config_sha256", "index_generation_id"),
    }


def native_run_config(root: Path, plan: dict[str, Any]) -> dict[str, Any]:
    profile = plan["config"]
    runtime = plan["runtime"]["config"]
    requests: Counter[str] = Counter()
    for path in (root / "model-calls").glob("*.json"):
        attempt = json.loads(path.read_bytes())
        request = attempt["request"]
        options = _fields(
            request, "reasoning_effort", "reasoning_split", "temperature", "top_p", "n", "stop"
        )
        for key in ("thinking", "response_format"):
            if isinstance(request.get(key), dict):
                options[key] = _fields(request[key], "type")
        response = attempt.get("response")
        response_model = response.get("model") if isinstance(response, dict) else None
        entry = {
            "role": attempt["stage"],
            "model": request["model"],
            "reported_model": response_model if isinstance(response_model, str) else None,
            "http_status": attempt.get("status"),
            "options": options,
        }
        requests[json.dumps(entry, sort_keys=True)] += 1
    return {
        **_identity(plan),
        "dataset": profile["dataset"],
        "diagnostic": plan["diagnostic"],
        "queries": len(plan["question_ids"]),
        "dataset_sha256": plan["source_sha256"],
        "protocol_sha256": plan["protocol_sha256"],
        "timeout_seconds": profile["timeout_seconds"],
        "models_at_precheck": {
            **_fields(plan["runtime"]["models"], "extraction", "embedding"),
            **_fields(plan["bindings"], "answer", "judge"),
        },
        "index": {
            "origin": "indexed by this workflow, including saved ingestion on resume",
            **_fields(runtime.get("index", {}), "embedding_dimensions", "insights_enabled"),
            **_fields(runtime.get("database", {}), "vector_index_mode"),
            "profile_enabled": runtime.get("profile", {}).get("enabled"),
            "extraction_reasoning_effort": runtime.get("models", {})
            .get("reasoning_effort", {})
            .get("extraction"),
        },
        "recall": _recall_settings(runtime, "fast" if profile["dataset"] == "lme500" else "normal"),
        "scoring_requests": [
            {**json.loads(entry), "count": count} for entry, count in sorted(requests.items())
        ],
    }


def resource_run_config(plan: dict[str, Any], summary: dict[str, Any]) -> dict[str, Any]:
    limits = plan["capabilities"].get("limits", {})
    return {
        **_identity(plan),
        **_fields(plan, "dataset", "corpus_revision", "labels_revision", "track"),
        **_fields(summary, "diagnostic", "queries_scored", "total_queries", "corpus_pages"),
        "index": {
            "origin": "indexed by this workflow, including saved ingestion on resume",
            **_fields(limits.get("index", {}), "embedding_dimensions"),
            **_fields(
                limits.get("resource", {}),
                "generate_abstract",
                "pdf_parser",
                "index_page_embeddings",
                "pdf_layout_embeddings",
            ),
        },
        "recall": {**_recall_settings(limits, plan["recall"]["level"]), **plan["recall"]},
        "models": None,
        "answer_calls": 0,
        "judge_calls": 0,
        "latency_clock": "client call start to complete native recall response",
        "scored_output": "ordered distinct page IDs mapped from recall items",
    }
