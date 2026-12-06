#!/usr/bin/env python3
"""Recompute the November 29 Finance report from its public saved rankings and clocks."""

from __future__ import annotations

import argparse
import json
import math
import statistics
from pathlib import Path
from typing import Any

from oamb.workloads.vidore import score

BUNDLE = Path(__file__).resolve().parents[1] / "eval_results" / "vidore-v3-finance-en-20261129"
SYSTEMS = ("oam", "hindsight")


def _read_rows(path: Path, settings: dict[str, Any]) -> list[dict[str, Any]]:
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    identifiers = {row["query_id"] for row in rows}
    development = sum(row["cohort"] == "development" for row in rows)
    if (
        len(rows) != len(identifiers)
        or len(rows) != settings["queries"]
        or development != settings["development_queries"]
    ):
        raise ValueError(f"Unexpected query coverage in {path.name}")
    for row in rows:
        if row["cohort"] not in {"development", "non_development"} or not row["relevance"]:
            raise ValueError(f"Missing cohort or relevance judgments in {path.name}")
        if any(type(grade) is not int or grade <= 0 for grade in row["relevance"].values()):
            raise ValueError(f"Invalid relevance judgments in {path.name}")
        for system in SYSTEMS:
            ranking = row[system]["ranked_pages"]
            seconds = row[system]["caller_seconds"]
            if len(ranking) != len(set(ranking)) or not math.isfinite(seconds) or seconds < 0:
                raise ValueError(f"Invalid ranking or caller time in {path.name}")
    return rows


def _metrics(rows: list[dict[str, Any]], system: str) -> dict[str, Any]:
    metrics = [score(row[system]["ranked_pages"], row["relevance"]) for row in rows]
    seconds = [row[system]["caller_seconds"] for row in rows]
    return {
        "queries": len(rows),
        "ndcg@10": statistics.mean(item["ndcg@10"] for item in metrics),
        "recall@10": statistics.mean(item["recall@10"] for item in metrics),
        "p50_seconds": statistics.median(seconds),
        "p95_seconds": statistics.quantiles(seconds, n=100, method="inclusive")[94],
        "median_evidence_tokens": statistics.median(row[system]["evidence_tokens"] for row in rows)
        if system == "oam"
        else None,
    }


def _accuracy(metrics: dict[str, Any]) -> str:
    return f"{metrics['ndcg@10']:.4%} / {metrics['recall@10']:.4%}"


def _latency(metrics: dict[str, Any]) -> str:
    return f"{metrics['p50_seconds']:.3f} / {metrics['p95_seconds']:.3f} s"


def _gap(oam: dict[str, Any], hs: dict[str, Any]) -> str:
    return f"{100 * sum(oam[key] - hs[key] for key in ('ndcg@10', 'recall@10')):+.3f} pp"


def _tables(config: dict[str, Any], results: dict[str, Any]) -> dict[str, str]:
    full = [
        "| Format | System | nDCG@10 / Recall@10 | Combined gap | Caller p50 / p95 | Median evidence tokens |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    subset = [
        "| Format | OAM nDCG@10 / Recall@10 | Hindsight nDCG@10 / Recall@10 | Combined gap | OAM p50 / p95 | Hindsight p50 / p95 |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for track, cohorts in results.items():
        label = "PDF" if track == "pdf" else "Markdown"
        oam, hs = (cohorts["full"][system] for system in SYSTEMS)
        full += [
            f"| {label} | OAM | {_accuracy(oam)} | {_gap(oam, hs)} | {_latency(oam)} | {oam['median_evidence_tokens']:,.0f} |",
            f"| {label} | Hindsight | {_accuracy(hs)} | Reference | {_latency(hs)} | Unavailable |",
        ]
        oam, hs = (cohorts["non_development"][system] for system in SYSTEMS)
        subset.append(
            f"| {label} | {_accuracy(oam)} | {_accuracy(hs)} | {_gap(oam, hs)} | {_latency(oam)} | {_latency(hs)} |"
        )
    recall, models, tracks = (config[key] for key in ("recall", "models", "tracks"))
    settings = [
        "| Setting | Markdown | PDF |",
        "| --- | --- | --- |",
        f"| OAM API | `{recall['method']} {recall['path']}` | Same |",
        f"| Request | `{recall['level']}`, `include.ranked_pages: {str(recall['ranked_pages']).lower()}`, default {recall['context_max_tokens']:,} evidence tokens | Same |",
        f"| Ranking limits | {recall['channel_candidates']} candidates per channel, {recall['rerank_candidates']} rerank candidates | Same |",
        f"| Models | `{models['embedding']}`, `{models['decision']}`, optional `{models['reranker']}` | Same |",
        f"| Normal request deadline | {recall['normal_deadline_seconds']} s | Same |",
    ]
    md, pdf = (tracks[track] for track in ("markdown", "pdf"))
    settings += [
        f"| Jev relevance batches | {md['jev_relevance_batches']} | {pdf['jev_relevance_batches']} |",
        f"| Qwen cutoff | {md['qwen_deadline_seconds']} s, also bounded by Jev completion | {pdf['qwen_deadline_seconds']} s |",
        f"| Qwen input | Up to {md['qwen_text_pages']} page texts | Up to {pdf['qwen_text_pages']} page texts and {pdf['qwen_thumbnail_count']} thumbnails at {pdf['qwen_thumbnail_pixels']} px |",
        f"| Offered query interval | {md['offered_interval_seconds']} s | {pdf['offered_interval_seconds']} s |",
        f"| Reused / new recalls | {md['development_queries']} / {md['new_recalls']} | {pdf['development_queries']} / {pdf['new_recalls']} |",
    ]
    return {
        name: "\n".join(lines)
        for name, lines in (("full", full), ("non-development", subset), ("settings", settings))
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, default=BUNDLE, help="directory of saved artifacts")
    report = parser.add_mutually_exclusive_group()
    report.add_argument("--check-report", action="store_true")
    report.add_argument("--update-report", action="store_true")
    args = parser.parse_args()
    config = json.loads((args.bundle / "run-config.json").read_bytes())
    results: dict[str, Any] = {}
    for track, settings in config["tracks"].items():
        rows = _read_rows(args.bundle / f"{track}-queries.jsonl", settings)
        results[track] = {
            "full": {system: _metrics(rows, system) for system in SYSTEMS},
            "non_development": {
                system: _metrics(
                    [row for row in rows if row["cohort"] == "non_development"], system
                )
                for system in SYSTEMS
            },
        }
    if args.check_report or args.update_report:
        path = args.bundle / "report.md"
        text = path.read_text()
        for name, table in _tables(config, results).items():
            start, end = f"<!-- {name}:start -->\n", f"\n<!-- {name}:end -->"
            head, _, tail = text.partition(start)
            old, _, tail = tail.partition(end)
            if not head or not tail or (args.check_report and old != table):
                parser.error(f"{name} table differs from the saved run")
            text = head + start + table + end + tail
        if args.update_report:
            path.write_text(text)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
