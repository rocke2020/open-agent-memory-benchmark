from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest
import tiktoken

from oamb import resource_workflow as workflow
from oamb.memory_systems.oam import OAMAdapter
from oamb.workloads import vidore
from tests.workloads.test_vidore import parquet


@pytest.mark.parametrize("track", ["markdown", "pdf"])
def test_resource_run_scores_final_context_and_resumes(tmp_path, monkeypatch, track):
    parquet(
        tmp_path,
        "corpus",
        [{"corpus_id": 4, "doc_id": "report", "page_number_in_doc": 0, "markdown": "evidence"}],
    )
    parquet(tmp_path, "english-queries", [{"id": "q", "text": "original question"}])
    parquet(
        tmp_path, "english-qrels", [{"query-id": "q", "corpus-id": "corpus-test-4", "score": 2}]
    )
    if track == "pdf":
        pdfium = pytest.importorskip("pypdfium2")
        parquet(tmp_path, "documents_metadata", [{"doc_id": "report", "file_name": "Report.pdf"}])
        (tmp_path / "pdfs").mkdir()
        document = pdfium.PdfDocument.new()
        document.new_page(612, 792).close()
        document.save(tmp_path / "pdfs" / "Report.pdf")
        document.close()
    monkeypatch.setattr(vidore, "download", lambda track: (tmp_path, tmp_path))

    document_id = "report" if track == "pdf" else "corpus-test-4"
    capabilities = {
        "contract_version": "0.0.1",
        "index_generation_id": "g",
        "config_sha256": "c",
        "limits": {
            "resource": {"max_bytes": 100_000, "max_pdf_pages": 100},
            "api": {"max_request_bytes": 200_000},
        },
    }
    context = "Page evidence"
    tokens = len(tiktoken.get_encoding("o200k_base").encode_ordinary(context))
    requests = []

    def handle(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        requests.append(path)
        if path == "/health/ready":
            return httpx.Response(200, json={"ready": True})
        if path == "/v1/capabilities":
            return httpx.Response(200, json=capabilities)
        if path == "/v1/users":
            assert request.headers["Authorization"] == "Bearer test-root"
            return httpx.Response(200, json={**json.loads(request.content), "secret": "user-key"})
        assert request.headers["Authorization"] == "Bearer user-key"
        if path.endswith("/resources"):
            assert request.headers["Idempotency-Key"]
            if track == "markdown":
                assert json.loads(request.content) == {
                    "input_type": "document",
                    "document_id": document_id,
                    "update_mode": "replace",
                    "text": "evidence",
                }
            else:
                assert b'filename="Report.pdf"' in request.content
                assert b"%PDF-" in request.content
            return httpx.Response(
                202, json={"source_id": document_id, "revision": 1, "operation_id": "op"}
            )
        if path.endswith("/operations/op"):
            return httpx.Response(
                200,
                json={
                    "source_id": document_id,
                    "revision": 1,
                    "operation_id": "op",
                    "status": "succeeded",
                    "readiness": {"source_searchable": True},
                    "stage_state": {"parse_coverage": "complete", "abstract_state": "current"},
                    "usage": {"coverage": "complete", "total_tokens": 20, "reasoning_tokens": 8},
                },
            )
        assert path == "/v1/recall"
        request_body = json.loads(request.content)
        assert request_body["query"] == "original question"
        assert request_body["recall_level"] == "fast"
        assert request_body["overrides"]["context_max_tokens"] == 8000
        return httpx.Response(
            200,
            json={
                "items": [
                    {
                        "kind": "resource_passage",
                        "origin": "evidence",
                        "citations": [{"source_id": document_id, "source_version": 1, "page": 1}],
                    }
                ],
                "context": context,
                "context_tokens": tokens,
                "diagnostics": {
                    "generation_id": "g",
                    "recall_level": "fast",
                    "generative_calls": 0,
                    "degraded": [],
                    "partial": False,
                    "readiness": "ready",
                },
            },
        )

    root = tmp_path / "run"
    with httpx.Client(transport=httpx.MockTransport(handle)) as http:
        adapter = OAMAdapter(http, "http://test", lambda *_: None)
        workflow.precheck(adapter, root, track, None)
        summary = workflow.run(adapter, "test-root", root, resume=False)
        assert summary["diagnostic"] is True
        assert summary["ndcg@10"] == summary["recall@10"] == 1
        assert summary["mean_context_tokens"] == tokens
        assert summary["generation_usage"]["total_tokens"] == 20
        assert summary["generation_usage"]["reasoning_tokens"] == 8
        results = list((root / "results").glob("*.json"))
        assert len(results) == 1
        assert json.loads(results[0].read_bytes())["ranked_page_ids"] == ["corpus-test-4"]
        requests.clear()
        assert workflow.run(adapter, "test-root", root, resume=True) == summary
        assert requests == ["/health/ready", "/v1/capabilities"]
        requests.clear()
        other = OAMAdapter(http, "http://other", lambda *_: None)
        with pytest.raises(ValueError, match="endpoint changed"):
            workflow.run(other, "test-root", root, resume=True)
        assert not requests
        with monkeypatch.context() as patch:
            patch.setattr(vidore, "CONTEXT_TOKENS", 9000)
            with pytest.raises(ValueError, match="recall settings changed"):
                workflow.run(adapter, "test-root", root, resume=True)
        source = next((root / "inputs").iterdir())
        assert isinstance(source, Path)
        source.write_bytes(b"changed")
        with pytest.raises(ValueError, match="input changed"):
            workflow.run(adapter, "test-root", root, resume=True)
