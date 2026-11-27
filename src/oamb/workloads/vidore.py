"""The English ViDoRe V3 HR page corpus and its graded retrieval metrics."""

from __future__ import annotations

import math
from collections import defaultdict
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel

Track = Literal["markdown", "pdf"]
CORPUS_REPO = "vidore/vidore_v3_hr"
CORPUS_REV = "0cdf0979f2c5a0fd3e335e6373b9da48a9fe3bc3"
LABELS_REPO = "vidore/vidore_v3_hr_mteb_format"
LABELS_REV = "bc7d43d64815ed30f664168c8052106484aba7fd"
CONTEXT_TOKENS = 8000
HR_CORPUS_PAGES = 1110
HR_ENGLISH_QUERIES = 318


class Resource(BaseModel):
    id: str
    path: str
    page_ids: list[str]


class Query(BaseModel):
    id: str
    text: str
    qrels: dict[str, int]


class Suite(BaseModel):
    resources: list[Resource]
    queries: list[Query]
    corpus_pages: int
    total_queries: int
    blank_markdown_pages: int = 0
    missing_pdf_pages: int = 0


def download(track: Track) -> tuple[Path, Path]:
    from huggingface_hub import snapshot_download

    patterns = ["corpus/*.parquet"]
    if track == "pdf":
        patterns += ["documents_metadata/*.parquet", "pdfs/*.pdf"]
    return (
        Path(
            snapshot_download(
                CORPUS_REPO,
                repo_type="dataset",
                revision=CORPUS_REV,
                allow_patterns=patterns,
            )
        ),
        Path(
            snapshot_download(
                LABELS_REPO,
                repo_type="dataset",
                revision=LABELS_REV,
                allow_patterns=["english-queries/*.parquet", "english-qrels/*.parquet"],
            )
        ),
    )


def _rows(root: Path, directory: str, columns: list[str]) -> list[dict[str, Any]]:
    import pyarrow.parquet as pq  # type: ignore[import-untyped]

    files = sorted((root / directory).glob("*.parquet"))
    if not files:
        raise ValueError(f"missing ViDoRe parquet data in {directory}")
    return [row for file in files for row in pq.read_table(file, columns=columns).to_pylist()]


def prepare(corpus: Path, labels: Path, track: Track, out: Path, limit: int | None) -> Suite:
    columns = ["corpus_id", "doc_id", "page_number_in_doc"]
    if track == "markdown":
        columns.append("markdown")
    pages = _rows(corpus, "corpus", columns)
    page_ids = {f"corpus-test-{page['corpus_id']}" for page in pages}
    rows = _rows(labels, "english-queries", ["id", "text"])
    query_ids = {str(row["id"]) for row in rows}
    if len(page_ids) != len(pages) or not page_ids or len(query_ids) != len(rows) or not query_ids:
        raise ValueError("ViDoRe requires nonempty unique page and query IDs")
    qrels: dict[str, dict[str, int]] = defaultdict(dict)
    for rel in _rows(labels, "english-qrels", ["query-id", "corpus-id", "score"]):
        query_id, page_id, grade = str(rel["query-id"]), str(rel["corpus-id"]), rel["score"]
        if page_id not in page_ids or grade not in (0, 1, 2):
            raise ValueError("ViDoRe relevance row has an unknown ID or grade")
        # The English qrels shard also contains other languages’ query IDs.
        if query_id not in query_ids:
            continue
        if page_id in qrels[query_id]:
            raise ValueError("duplicate ViDoRe relevance row")
        qrels[query_id][page_id] = grade
    queries = [
        Query(
            id=str(row["id"]),
            text=row["text"],
            qrels={page: grade for page, grade in qrels[str(row["id"])].items() if grade > 0},
        )
        for row in rows
    ]
    if any(not query.qrels or not query.text.strip() for query in queries):
        raise ValueError("ViDoRe query lacks positive relevance or text")
    if limit is not None and not 1 <= limit <= len(queries):
        raise ValueError("query limit must be within the English query set")
    out.mkdir()
    if track == "pdf":
        resources, missing = _prepare_pdfs(corpus, pages, out)
        blanks = 0
    else:
        resources = []
        for page in pages:
            body = page["markdown"]
            if body and body.strip():
                page_id = f"corpus-test-{page['corpus_id']}"
                path = out / f"{page_id}.txt"
                path.write_text(body, encoding="utf-8")
                resources.append(Resource(id=page_id, path=path.name, page_ids=[page_id]))
        blanks = len(pages) - len(resources)
        missing = 0
    if not resources:
        raise ValueError("ViDoRe has no ingestible resources")
    return Suite(
        resources=resources,
        queries=queries[:limit],
        corpus_pages=len(pages),
        total_queries=len(queries),
        blank_markdown_pages=blanks,
        missing_pdf_pages=missing,
    )


def _prepare_pdfs(
    corpus: Path,
    pages: list[dict[str, Any]],
    out: Path,
) -> tuple[list[Resource], int]:
    import pypdfium2 as pdfium  # type: ignore[import-untyped]

    filenames = {
        row["doc_id"]: row["file_name"]
        for row in _rows(corpus, "documents_metadata", ["doc_id", "file_name"])
    }
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for page in pages:
        groups[page["doc_id"]].append(page)
    resources = []
    missing = 0
    for doc_id, group in sorted(groups.items()):
        filename = Path(filenames[doc_id]).name
        path = out / filename
        if path.exists() or path.suffix.lower() != ".pdf":
            raise ValueError("ViDoRe PDF filename must be unique")
        ids = []
        with pdfium.PdfDocument(corpus / "pdfs" / filename) as original:
            combined = pdfium.PdfDocument.new()
            try:
                for page in sorted(group, key=lambda row: row["page_number_in_doc"]):
                    number = page["page_number_in_doc"]
                    if 0 <= number < len(original):
                        combined.import_pages(original, [number])
                    else:
                        # Preserve the corpus ordinal and grade, as AMB does.
                        combined.new_page(612, 792).close()
                        missing += 1
                    ids.append(f"corpus-test-{page['corpus_id']}")
                combined.save(path)
            finally:
                combined.close()
        resources.append(Resource(id=doc_id, path=filename, page_ids=ids))
    return resources, missing


def ranked_pages(
    items: list[dict[str, Any]],
    page_ids: dict[str, list[str]],
    track: Track,
) -> list[str]:
    ranking = []
    for item in items:
        citations = item.get("citations", [])
        if (
            item.get("kind") != "resource_passage"
            or item.get("origin") != "evidence"
            or len(citations) != 1
        ):
            raise ValueError("ViDoRe recall returned an item without Resource provenance")
        citation = citations[0]
        ids = page_ids.get(citation.get("source_id", ""))
        if ids is None or citation.get("source_version") != 1:
            raise ValueError("ViDoRe recall returned an unknown Resource revision")
        page = citation.get("page") if track == "pdf" else 1
        if type(page) is not int or not 1 <= page <= len(ids):
            raise ValueError("ViDoRe recall returned an invalid page ordinal")
        ranking.append(ids[page - 1])
    return list(dict.fromkeys(ranking))


def score(ranking: list[str], qrels: dict[str, int]) -> dict[str, float]:
    """Linear-gain nDCG and positive-page recall at the AMB headline cutoff."""

    def discounted(grades: list[int]) -> float:
        return sum(grade / math.log2(rank + 2) for rank, grade in enumerate(grades[:10]))

    actual = [qrels.get(page, 0) for page in ranking[:10]]
    ideal = sorted(qrels.values(), reverse=True)
    return {
        "ndcg@10": discounted(actual) / discounted(ideal),
        "recall@10": sum(grade > 0 for grade in actual) / len(qrels),
    }
