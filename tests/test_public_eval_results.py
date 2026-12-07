from __future__ import annotations

import csv
import statistics
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "eval_results"


def test_public_results_contain_only_final_bundles_and_lme60_report():
    assert {path.name for path in RESULTS.iterdir() if path.is_dir()} == {
        "lme60",
        "lme500-20261122",
        "beam10m-20261127",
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
