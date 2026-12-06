# Run the ViDoRe V3 HR Resource workflow

## Overview

The bundled `--resources` runner loads ViDoRe V3 HR and uses OAM Fast recall. The published Finance English evaluation used native Normal recall over existing annual-report indexes. [ViDoRe V3 Finance English method and results](../eval_results/vidore-v3-finance-en-20261129/report.md)

The HR runner's PDF and Markdown tracks use the same 1,110-page corpus, 318 English queries and graded relevance labels. They measure retrieval within an 8,000-token context cap. An answer model and judge are unnecessary for these ranking metrics. [ViDoRe V3 HR](https://huggingface.co/datasets/vidore/vidore_v3_hr) · [AMB scoring protocol](https://github.com/vectorize-io/agent-memory-benchmark/blob/01bd83f3fa5245d6be3986cfab81fdd828f26acd/src/memory_bench/dataset/knowledge.py#L41-L77)

| Track | Input to OAM | Page identity |
| --- | --- | --- |
| `markdown` | One plain-text Resource per nonblank OCR Markdown page | Resource ID identifies the page. The 12 blank pages remain in the relevance labels. |
| `pdf` | 14 PDFs rebuilt by importing each source's benchmark pages in order, retaining their content and text layers | The Resource ID and 1-based OAM page locator map to the original benchmark page ID. |

## 1. Prepare isolated OAM and dataset inputs

Build OAM 0.2.1 from source at `6861175c2a40a9792a5cd207c13351945cdc4acf`. Follow the source-build instructions to start a dedicated API, indexing worker and PostgreSQL volume. Record the deployed revision, indexing model bindings and effective settings with your results. [OAM deployment guide](https://github.com/rocke2020/open-agent-memory/blob/6861175c2a40a9792a5cd207c13351945cdc4acf/deploy/README.md)

For PDF, add this setting to the isolated deployment's operator YAML before startup. The longest reassembled PDF has 202 pages. Use the same YAML for the API and worker and configure document vision for pages that require it. Precheck checks the effective PDF page and upload limits.

```yaml
resource:
  max_pdf_pages: 202
```

Create the private client environment file referenced below. Set `OAMB_OAM_BASE_URL` to the isolated API URL and `OAMB_OAM_ROOT_KEY` to that deployment's administrator key.

Precheck downloads the pinned corpus and query files with their relevance judgments into the Hugging Face cache. The download contains up to about 500 MB. Prepared input files, their hashes and the fixed question set stay under the requested output directory. Keep these inputs outside Git. [Pinned corpus](https://huggingface.co/datasets/vidore/vidore_v3_hr/tree/0cdf0979f2c5a0fd3e335e6373b9da48a9fe3bc3) · [Pinned queries and relevance judgments](https://huggingface.co/datasets/vidore/vidore_v3_hr_mteb_format/tree/bc7d43d64815ed30f664168c8052106484aba7fd)

HR annotations and relevance judgments are CC BY 4.0. Source PDFs and their parsed text follow the respective publishers' terms. [Dataset license](https://huggingface.co/datasets/vidore/vidore_v3_hr#license-information)

```bash
./precheck.sh --resources --track pdf --query-limit 20 \
  --env-file outputs/oam-services/resources/client.env --output outputs/vidore-pdf-example
./run.sh --resources outputs/vidore-pdf-example \
  --env-file outputs/oam-services/resources/client.env
```

Omit `--query-limit` to score all 318 questions. A smaller limit selects a diagnostic query subset and indexes the same full corpus. Use a second output directory and `--track markdown` for the other track, with identical query selection. PDF and Markdown each use a fresh OAM user collection. Run one process per output directory.

Indexing uses the deployed OAM's embedding and abstract models, plus its document vision model for applicable PDF pages. The Markdown track indexes 1,098 Resources, each with an abstract operation, even when only one query is selected. Before a large paid run, estimate indexing calls and tokens from a small representative ingestion probe and set an indexing budget. Use `--resume` with the original output directory, OAM URL, configuration, index generation and prepared inputs. Resume reuses saved indexing and query results or continues polling an operation that timed out locally. If the recorded operation reached a terminal failure, retain the run directory and inspect its receipts. Start with a fresh output directory after resolving the cause.

## 2. Inspect results

`summary.json` records nDCG@10, Recall@10, question coverage, mean returned context tokens, median/p95 retrieval latency, recorded indexing duration and reported usage. Generation and embedding usage are separate. `run-config.json` records the OAMB Git HEAD and dirty flag at precheck, dataset revisions, recall request settings, observable deployment limits and index configuration hash. The Resources HTTP workflow cannot inspect the OAM image revision or model bindings. Include those from the isolated deployment when publishing a result. Reasoning tokens are a breakdown of reported output usage when supplied by the provider. Usage coverage and null fields identify incomplete reporting.

nDCG@10 ranks pages using their linear relevance grades, discounts lower ranks and divides by the best possible top-ten score. Recall@10 divides the number of positively judged pages retrieved in the top ten distinct pages by the total number of positively judged pages for that query. The scorer uses final recall items in response order, so the context budget and OAM's result limit affect these scores. Repeated hits on a page count once. Zero-hit queries remain in the mean.

`results/` contains the ranking, qrels, scores and exact returned context per query. `indexing/` contains accepted and ready operation receipts. `raw/` contains API response and JSON request records with credentials omitted. The uploaded PDF bytes are preserved in `inputs/` with their hashes in `plan.json`. Keep the run directory private because it contains the user key and source text.

The inputs and page metric follow AMB's HR retrieval tracks, including its PDF reassembly. A comparison with published Hindsight results must account for the different search settings and result budget. The published Hindsight run enables a multimodal reranker. The OAM track evaluates shipped Fast recall with its 8,000-token context cap. [AMB PDF loader](https://github.com/vectorize-io/agent-memory-benchmark/blob/01bd83f3fa5245d6be3986cfab81fdd828f26acd/src/memory_bench/dataset/knowledge_data.py#L174-L240), [Hindsight run settings](https://github.com/vectorize-io/agent-memory-benchmark/blob/01bd83f3fa5245d6be3986cfab81fdd828f26acd/src/memory_bench/memory/hindsight_knowledge.py#L17-L39)
