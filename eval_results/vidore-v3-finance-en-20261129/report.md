# ViDoRe V3 Finance English (November 29, 2026)

## Overview

On all 309 English queries per format, OAM's native ranked Resource recall led the published Hindsight baseline by **0.609 combined percentage points on Markdown** and **0.526 on PDF**, with an **8,000-token evidence cap**. Caller p95 was **55.9% lower on Markdown** and **25.4% lower on PDF**. Markdown median latency was 31.1% higher and PDF median latency was 9.4% lower. On the 293 queries per format outside the development set, Hindsight led on the combined score and OAM still had lower caller p95.

## 1. Full-cohort results

The corpus contains 2,942 pages from six annual reports. The Markdown input covers 2,923 nonblank OCR pages and 19 blank page slots. Both runs used the original English queries and graded page judgments. The Agent Memory Benchmark (AMB) scorer evaluates the first ten distinct page references. nDCG@10 rewards placing more relevant pages earlier. Recall@10 measures the fraction of judged relevant pages recovered. The combined gap is the difference between the sums of the two unrounded percentages. [Finance English dataset](https://huggingface.co/datasets/vidore/vidore_v3_finance_en) · [Pinned AMB scorer](https://github.com/vectorize-io/agent-memory-benchmark/blob/01bd83f3fa5245d6be3986cfab81fdd828f26acd/src/memory_bench/dataset/knowledge.py)

We thank the ViDoRe V3 authors, annotators and maintainers for publishing the benchmark and its evaluation code. [ViDoRe V3 paper](https://arxiv.org/abs/2601.08620) · [Official ViDoRe benchmark repository](https://github.com/illuin-tech/vidore-benchmark)

<!-- full:start -->
| Format | System | nDCG@10 / Recall@10 | Combined gap | Caller p50 / p95 | Median evidence tokens |
| --- | --- | ---: | ---: | ---: | ---: |
| Markdown | OAM | 72.6051% / 75.6632% | +0.609 pp | 1.874 / 2.205 s | 7,908 |
| Markdown | Hindsight | 72.4581% / 75.2017% | Reference | 1.429 / 5.005 s | Unavailable |
| PDF | OAM | 74.7672% / 79.0989% | +0.526 pp | 3.872 / 4.631 s | 7,936 |
| PDF | Hindsight | 74.7760% / 78.5645% | Reference | 4.275 / 6.206 s | Unavailable |
<!-- full:end -->

OAM timing runs from offered arrival to receipt of the complete native response. Hindsight timing comes from the published AMB Knowledge Bank run on the same queries. The timings describe separately operated deployments. The Hindsight archive provides ranked page IDs and timing. Comparable returned evidence token counts are unavailable. [Published Hindsight Markdown results](https://raw.githubusercontent.com/vectorize-io/agent-memory-benchmark/01bd83f3fa5245d6be3986cfab81fdd828f26acd/outputs/vidore-v3-markdown/hindsight-kb/retrieval/finance_en.json.gz) · [Published Hindsight PDF results](https://raw.githubusercontent.com/vectorize-io/agent-memory-benchmark/01bd83f3fa5245d6be3986cfab81fdd828f26acd/outputs/vidore-v3-pdf/hindsight-kb/retrieval/finance_en.json.gz)

## 2. Configuration used

The settings below come from the frozen runtime and evaluation selection. The [recorded configuration](run-config.json) includes the corpus and relevance-label revisions, runtime and build digests, retry policy, and Hindsight baseline revisions and settings.

<!-- settings:start -->
| Setting | Markdown | PDF |
| --- | --- | --- |
| OAM API | `POST /v1/recall` | Same |
| Request | `normal`, `include.ranked_pages: true`, default 8,000 evidence tokens | Same |
| Ranking limits | 96 candidates per channel, 64 rerank candidates | Same |
| Models | `google/embeddinggemma-2`, `jev-1.14.0`, optional `qwen3-vl-rerank` | Same |
| Normal request deadline | 16 s | Same |
| Jev relevance batches | 4 | 2 |
| Qwen cutoff | 2 s, also bounded by Jev completion | 4.75 s |
| Qwen input | Up to 24 page texts | Up to 64 page texts and 8 thumbnails at 640 px |
| Offered query interval | 10 s | 9 s |
| Reused / new recalls | 16 / 293 | 16 / 293 |
<!-- settings:end -->

The benchmark indexed OCR Markdown per nonblank page. Its PDF index retained the original files, text and page images. OAM embeds the complete original query and combines dense retrieval with BM25. Jev reranks complete indexed page text and checks applicability for leading PDF pages. Optional Qwen scores apply only when they meet the deadline and ranking conditions. The experimental PDF visual gate was off. The first ten distinct page IDs are scored before the API attaches evidence under its token cap. [Pinned OAM recall API](https://github.com/rocke2020/open-agent-memory/blob/7ba196927bf765fe9548666050981719596f5dac/docs/api.md#recall)

The evaluation reused existing indexes and 32 matching development receipts. The other 586 recalls completed on their first attempt. All 618 results included at least ten distinct ranked pages. Qwen scores applied on 257 Markdown and 295 PDF queries. One optional PDF reranker call failed and the native recall succeeded using the available scores. Indexing, answer and judge calls were zero during this evaluation.

Hindsight used its Knowledge Bank with `embeddinggemma-2`, `hs-decide-1-flash-mm`, and stock 512-token text passages. AMB records which commits indexed and searched each format, along with the commands. [Pinned Hindsight run recipe](https://github.com/vectorize-io/agent-memory-benchmark/blob/01bd83f3fa5245d6be3986cfab81fdd828f26acd/src/memory_bench/memory/hindsight_knowledge.py#L18-L40)

## 3. Cohort breakdown

The full set includes 16 queries per format used during development. The other 293 form the non-development cohort. Earlier experiments also inspected results from that cohort. On those 293 queries per format, OAM had lower caller p95 and Hindsight had a higher combined score.

<!-- non-development:start -->
| Format | OAM nDCG@10 / Recall@10 | Hindsight nDCG@10 / Recall@10 | Combined gap | OAM p50 / p95 | Hindsight p50 / p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Markdown | 73.3327% / 75.8131% | 74.1310% / 76.7144% | -1.700 pp | 1.879 / 2.204 s | 1.429 / 5.073 s |
| PDF | 75.4935% / 79.6868% | 76.0869% / 79.8001% | -0.707 pp | 3.892 / 4.642 s | 4.256 / 6.161 s |
<!-- non-development:end -->

## 4. Recompute the results

The [Markdown rows](markdown-queries.jsonl) and [PDF rows](pdf-queries.jsonl) contain both systems' archived page rankings, shared relevance grades, and measured retrieval time for each query. OAM rows also record evidence tokens and whether the optional reranker applied. Page IDs and relevance grades come from the ViDoRe V3 authors and are shared under CC BY 4.0. The export omits source text and original files. [Pinned relevance labels](https://huggingface.co/datasets/vidore/vidore_v3_finance_en_mteb_format/tree/fa78cb14152b3dde8c5defdc4e3ddf50de69dfeb) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

From the OAMB checkout, run the offline scorer. It prints the summary and checks that the report's configuration and result tables match the saved files. With the locked dependencies already installed, the command needs no network, OAM server, credentials, or model calls.

```bash
PYTHONPATH=src uv run --locked python scripts/score_vidore_finance.py --check-report
```

A fresh rerun requires the original OAM build, a deployment with equivalent model bindings, and the recorded index preparation. The public `--resources` workflow currently runs ViDoRe HR with Fast recall. The command above reproduces the Finance scores and timing summaries from saved data. [Resources workflow](../../docs/resources.md)

[Evaluation Results](../README.md)
