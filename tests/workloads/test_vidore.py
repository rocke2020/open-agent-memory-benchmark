from __future__ import annotations

from pathlib import Path

import pyarrow as pa  # type: ignore[import-untyped]
import pyarrow.parquet as pq  # type: ignore[import-untyped]
import pytest

from oamb.workloads import vidore


def parquet(root: Path, name: str, rows: list[dict]) -> None:
    path = root / name / "test-00000-of-00001.parquet"
    path.parent.mkdir(parents=True)
    pq.write_table(pa.Table.from_pylist(rows), path)


def test_markdown_keeps_blank_gold_and_filters_only_questions(tmp_path):
    parquet(
        tmp_path,
        "corpus",
        [
            {"corpus_id": 10, "doc_id": "a", "page_number_in_doc": 0, "markdown": "evidence"},
            {"corpus_id": 11, "doc_id": "a", "page_number_in_doc": 1, "markdown": ""},
            {"corpus_id": 12, "doc_id": "b", "page_number_in_doc": 0, "markdown": "distractor"},
        ],
    )
    parquet(
        tmp_path, "english-queries", [{"id": "q1", "text": "first"}, {"id": "q2", "text": "last"}]
    )
    parquet(
        tmp_path,
        "english-qrels",
        [
            {"query-id": "q1", "corpus-id": "corpus-test-10", "score": 1},
            {"query-id": "q1", "corpus-id": "corpus-test-11", "score": 2},
            {"query-id": "q2", "corpus-id": "corpus-test-12", "score": 2},
            {"query-id": "other-language", "corpus-id": "corpus-test-12", "score": 1},
        ],
    )
    suite = vidore.prepare(tmp_path, tmp_path, "markdown", tmp_path / "prepared", 1)
    assert suite.corpus_pages == 3
    assert suite.blank_markdown_pages == 1
    assert [resource.page_ids for resource in suite.resources] == [
        ["corpus-test-10"],
        ["corpus-test-12"],
    ]
    assert [query.id for query in suite.queries] == ["q1"]
    assert suite.queries[0].qrels == {"corpus-test-10": 1, "corpus-test-11": 2}


def test_pdf_passages_deduplicate_by_mapped_page_in_return_order():
    def passage(page: int) -> dict:
        return {
            "kind": "resource_passage",
            "origin": "evidence",
            "citations": [{"source_id": "pdf", "source_version": 1, "page": page}],
        }

    ranking = vidore.ranked_pages(
        [passage(2), passage(2), passage(1)], {"pdf": ["first", "second"]}, "pdf"
    )
    assert ranking == ["second", "first"]
    scores = vidore.score(ranking, {"first": 2, "second": 1, "missing": 1})
    assert scores["recall@10"] == pytest.approx(2 / 3)
    assert scores["ndcg@10"] == pytest.approx(0.7224243, abs=1e-6)
    with pytest.raises(ValueError, match="page"):
        vidore.ranked_pages([passage(3)], {"pdf": ["first", "second"]}, "pdf")
