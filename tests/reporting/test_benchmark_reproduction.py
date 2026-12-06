import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_finance_public_artifacts_recompute_reported_metrics():
    command = [sys.executable, "scripts/score_vidore_finance.py", "--check-report"]
    result = subprocess.run(
        command,
        cwd=ROOT,
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert round(report["markdown"]["full"]["oam"]["ndcg@10"], 6) == 0.726051
    assert round(report["markdown"]["non_development"]["oam"]["p95_seconds"], 3) == 2.204
    assert round(report["pdf"]["full"]["hindsight"]["recall@10"], 6) == 0.785645
    assert report["pdf"]["non_development"]["oam"]["queries"] == 293


def test_native_export_uses_recorded_requests_and_omits_private_inputs(tmp_path):
    from oamb.reporting.run_config import native_run_config

    plan = {
        "config": {"dataset": "lme500", "timeout_seconds": 12, "source": "/private/history"},
        "diagnostic": True,
        "question_ids": ["q"],
        "source_sha256": "a" * 64,
        "protocol_sha256": "b" * 64,
        "capabilities": {"contract_version": "0.0.1", "config_sha256": "c" * 64},
        "runtime": {
            "models": {"extraction": "extract-as-configured", "embedding": "embed-as-configured"},
            "config": {
                "search": {"fast": {"context_max_tokens": 993}},
                "database": {"vector_index_mode": "small", "dsn": "secret-dsn"},
            },
        },
        "bindings": {"answer": "before-resume", "llm": "http://private-model"},
    }
    calls = tmp_path / "model-calls"
    calls.mkdir()
    (calls / "answer.json").write_text(
        json.dumps(
            {
                "stage": "answer",
                "status": 200,
                "request": {
                    "model": "actual-request-model",
                    "thinking": {"type": "adaptive"},
                    "messages": [{"role": "user", "content": "private prompt"}],
                },
                "response": {"model": "actual-response-model", "extra": "private response"},
            }
        )
    )
    config = native_run_config(tmp_path, plan)
    request = config["scoring_requests"][0]
    assert (request["role"], request["model"], request["reported_model"], request["count"]) == (
        "answer",
        "actual-request-model",
        "actual-response-model",
        1,
    )
    assert request["options"] == {"thinking": {"type": "adaptive"}}
    assert config["recall"]["context_max_tokens"] == 993
    assert all(
        value not in json.dumps(config)
        for value in (
            "secret-dsn",
            "/private/history",
            "http://private-model",
            "private prompt",
            "private response",
        )
    )


def test_native_export_keeps_failed_attempt_with_non_object_response(tmp_path):
    from oamb.reporting.run_config import native_run_config

    calls = tmp_path / "model-calls"
    calls.mkdir()
    (calls / "attempt.json").write_text(
        json.dumps(
            {
                "stage": "judge",
                "status": 502,
                "request": {"model": "judge-model"},
                "response": ["private detail"],
            }
        )
    )
    config = native_run_config(
        tmp_path,
        {
            "config": {"dataset": "beam10m", "timeout_seconds": 12},
            "diagnostic": True,
            "question_ids": ["q"],
            "source_sha256": "a" * 64,
            "protocol_sha256": "b" * 64,
            "capabilities": {},
            "runtime": {"models": {}, "config": {}},
            "bindings": {},
        },
    )
    assert config["scoring_requests"] == [
        {
            "role": "judge",
            "model": "judge-model",
            "reported_model": None,
            "http_status": 502,
            "options": {},
            "count": 1,
        }
    ]


def test_finance_scoring_rejects_duplicate_query(tmp_path):
    source = ROOT / "eval_results" / "vidore-v3-finance-en-20261129"
    (tmp_path / "run-config.json").symlink_to(source / "run-config.json")
    rows = (source / "markdown-queries.jsonl").read_text().splitlines()
    rows[-1] = rows[0]
    (tmp_path / "markdown-queries.jsonl").write_text("\n".join(rows) + "\n")
    result = subprocess.run(
        [sys.executable, "scripts/score_vidore_finance.py", "--bundle", str(tmp_path)],
        cwd=ROOT,
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert "Unexpected query coverage in markdown-queries.jsonl" in result.stderr
