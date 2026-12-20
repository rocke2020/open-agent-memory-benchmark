from __future__ import annotations

import csv
import math
import statistics
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "eval_results"


def test_public_results_contain_only_final_bundles_and_lme60_report():
    assert {path.name for path in RESULTS.iterdir() if path.is_dir()} == {
        "lme60",
        "lme500-20261122",
        "beam10m-20261127",
        "chat-memory-20261218",
        "legalbench-ragmini-20261125",
        "vidore-v3-finance-en-20261129",
    }
    lme60 = RESULTS / "lme60"
    assert {path.relative_to(lme60).as_posix() for path in lme60.rglob("*") if path.is_file()} == {
        "comparison-20260913-133717-82378/report.html",
    }


def test_lme500_public_scores_reproduce_full_result_without_internal_cohorts():
    with (RESULTS / "lme500-20261122/scores.csv").open(newline="") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames is not None and "cohort" not in reader.fieldnames
        rows = list(reader)
    assert len(rows) == len({row["question_id"] for row in rows}) == 500
    assert {row["correct"] for row in rows} == {"0", "1"}
    assert sum(int(row["correct"]) for row in rows) == 476
    assert sum(int(row["context_tokens"]) for row in rows) == 3_994_771


def test_chat_memory_scores_separate_completed_grading_from_retrieval_rechecks():
    with (RESULTS / "chat-memory-20261218/scores.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len({row["question_id"] for row in rows}) == 714
    # Keep the published measurement columns in place for spreadsheet formulas.
    assert list(rows[0])[5:11] == [
        "context_tokens",
        "answer_input_tokens",
        "partial_readiness",
        "recall_1_ms",
        "recall_2_ms",
        "recall_3_ms",
    ]
    assert {row["original_verdict"] for row in rows} == {"pass", "miss", "no_verdict"}
    assert sum(row["original_verdict"] == "pass" for row in rows) == 663
    completed = {"P17-CASE-010/d00": "0", "P17-CASE-010/d45": "1"}
    assert {
        row["question_id"]: row["reported_pass"]
        for row in rows
        if row["original_verdict"] == "no_verdict"
    } == completed
    recovered = {
        "P12-NEW-005/d03",
        "P12-NEW-005/d45",
        "P14-CASE-added-story/d15",
        "P17-CASE-008/d15",
    }
    for row in rows:
        if row["question_id"] not in completed:
            assert row["reported_pass"] == str(int(row["original_verdict"] == "pass"))
        if row["question_id"] in recovered:
            assert row["original_verdict"] == "miss" and row["incremental_pass"] == "1"
        else:
            assert row["incremental_pass"] == row["reported_pass"]
    assert sum(int(row["reported_pass"]) for row in rows) == 664
    assert sum(int(row["incremental_pass"]) for row in rows) == 668
    assert sum(int(row["context_tokens"]) for row in rows) == 7_688_614
    samples = sorted(float(row[f"recall_{i}_ms"]) for row in rows for i in (1, 2, 3))
    assert round(statistics.median(samples), 1) == 197.2
    assert round(samples[math.ceil(0.95 * len(samples)) - 1], 1) == 278.8


def test_beam10m_public_scores_reproduce_final_and_matched_results():
    with (RESULTS / "beam10m-20261127/scores.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len({row["question_id"] for row in rows}) == 200
    for arm, mean, passes in (
        ("formal_oam", 85.24, 179),
        ("matched_oam", 85.49, 180),
        ("matched_pastdev", 80.54, 172),
    ):
        scores = [float(row[f"{arm}_score"]) for row in rows]
        assert round(100 * statistics.mean(scores), 2) == mean
        assert sum(score >= 0.5 for score in scores) == passes


def test_legalbench_public_scores_reproduce_character_recall():
    with (RESULTS / "legalbench-ragmini-20261125/scores.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len({row["query_id"] for row in rows}) == 776
    recall = [float(row["character_recall_at_5"]) for row in rows]
    assert round(100 * statistics.mean(recall), 2) == 88.45
    assert recall.count(0) == 72
