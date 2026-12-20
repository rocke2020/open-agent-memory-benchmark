# Open Agent Memory Benchmark

English | [简体中文](README_CN.md) | [日本語](README_JA.md)

## Overview

Open Agent Memory Benchmark (OAMB) is the standalone evaluation repository for Open Agent Memory (OAM), with a publicly documented workflow for LME-500 and BEAM-10M. It covers dataset preparation, execution and reporting. OAMB publishes document retrieval results on [ViDoRe V3 Finance English](eval_results/vidore-v3-finance-en-20261129/report.md).

## OAM results

![LongMemEval S, BEAM-10M and LegalBench-RAG mini scores and context sizes, Chinese Chat Memory Benchmark 1.0 pass rates and retrieval times, and ViDoRe V3 Finance English PDF retrieval metrics](docs/assets/memory-performance.svg)

**DeepSeek Flash** extracted memory facts for the LongMemEval S and BEAM-10M indexes. **MiniMax M3.1 Flash** answered and judged both OAM runs.

### LongMemEval S

**OAM scored 476/500 (95.2%) on LME-500 with an 8,000-token context limit and a mean context of 7,990 tokens.** Fast recall uses PostgreSQL full-text search (FTS) for matching and ranks those matches with BM25 plus cover density, which rewards nearby query terms. Mean context fell **29.8%** from the earlier 18k run. [Evaluation and per-question scores](eval_results/lme500-20261122/README.md)

| LongMemEval S, full 500-question selection | OAM Fast FTS+BM25 (8k) | Hindsight (recorded AMB result) |
| --- | --- | --- |
| Accepted answers | **476/500 (95.2%)** | 473/500 (94.6%) |
| Mean saved formatted context, `o200k_base` | **7,990 tokens** | 43,125 tokens |
| Answer model | MiniMax M3.1 Flash | Gemini 3.1 Pro Preview |
| Judge model | MiniMax M3.1 Flash | Gemini 2.5 Flash Lite |

Both runs use the same 500 questions, fixed gold answers, and answer and category-judge templates from Agent Memory Benchmark (AMB). OAM scored **0.6 percentage points higher** with **81.47% fewer saved formatted context tokens**. The answer and judge models and memory pipelines differ. Hindsight's archive supplies formatted context for counting, and its answer template can use raw recall JSON when available. [Comparison details](eval_results/lme500-20261122/README.md#3-published-hindsight-comparison)

Scores can vary when answer and judge models are rerun. Published results describe the recorded run.

The 8k result comes from a benchmark adapter using retained OAM indexes. The native workflow below uses its own scoring templates. [Evaluation settings](eval_results/lme500-20261122/README.md#1-retrieval-and-scoring)

### Chat Memory Benchmark 1.0 (Chinese)

OAM passed **93.00% (664/714)** of the questions about six simulated users’ Chinese conversations. The score includes grades for all 714 original answers. On the same questions, OpenViking 0.5.2.1 scored **77.73%** and Hindsight 1.2.0 scored **71.85%**. DeepSeek Flash graded OAM’s answers. Codex provided the initial grades for the other two systems. [December 18 report](eval_results/chat-memory-20261218/README.md) · [Scoring method](eval_results/chat-memory-20261218/README.md#1-scoring-method) · [Per-question scores](eval_results/chat-memory-20261218/scores.csv)

During the evaluation, we fixed four retrieval bugs. Targeted rechecks raised the incremental score to **668/714 (93.56%)**. To limit costs, we did not rerun all 714 questions, so we report **664/714 (93.00%)** from the original answers.

### BEAM-10M

BEAM-10M tests complex memory across 200 questions in ten conversations of about 10 million tokens each. **OAM scored 84.49% mean rubric credit and passed 178/200 questions** with a **12,000-token retrieval context cap**. Saved answer contexts averaged **11,973 tokens**. [November 27 aggregate report](eval_results/beam10m-20261127/README.md)

Hindsight’s historical AMB result was **64.08% with 147/200 passes**. On the same questions, OAM scored **20.41 percentage points higher** and passed **31 more questions**. The runs used different answer and judge models. [November 27 comparison](eval_results/beam10m-20261127/README.md)

Past.dev published **85.03% and 179/200 passes** using GPT-5.6 Luna. For a fair comparison, we replayed all 200 questions using Past.dev’s saved retrieval. The replay earned **80.54% mean rubric credit and 172/200 passes** with a 12,000-token cap and adaptive MiniMax M3.1 Flash for answering and judging. OAM’s score was **3.95 percentage points** higher than this replay score. [Published baselines and matched replay](eval_results/beam10m-20261127/README.md)

### ViDoRe V3 Finance English

On **309 queries** over **2,942 PDF pages**, OAM scored **74.77% nDCG@10** and **79.10% Recall@10**. Hindsight’s published PDF scores were **74.78%** and **78.56%**, respectively. The 95th-percentile retrieval time was **4.63 s** for OAM and **6.21 s** for Hindsight. OAM used an **8,000-token evidence cap**. On the 293 queries outside the development set, Hindsight had the higher sum of nDCG@10 and Recall@10, and OAM had lower p95 latency. [ViDoRe V3 Finance English method and results](eval_results/vidore-v3-finance-en-20261129/report.md)

### LegalBench-RAG mini

**OAM reached 88.45% character Recall@5**, compared with **87.22%** for Hindsight's published run, on the same 776 questions and 714 documents. The matched scorer measures how much annotated evidence appears in the top five hits. Mean AMB-formatted retrieval context was **3,702 tokens for OAM** and **3,821 for Hindsight**. OAM used tuned Normal retrieval with model reranking. Scoring used zero answer or judge calls. [November 25 aggregate retrieval report](eval_results/legalbench-ragmini-20261125/README.md)

The [native OAM workflow](docs/native-oam.md) runs LME-500 and BEAM-10M through `./precheck.sh --oam` and `./run.sh --oam`. DeepSeek Flash answer profiles use **max** effort; the MiniMax M3.1 Flash LME profile uses **native adaptive** reasoning. Judges use high effort. Each run records the OAM configuration and model bindings. Keep the image revision with the run evidence. These measurements cover the recorded pipelines; a new deployment does not establish score parity.

The conversation evaluation report presents five metrics separately:

- **Answer accuracy** — correctness using retrieved memory.
- **Context tokens** — retrieved evidence shown to the answer model.
- **Indexing tokens** — supplier-reported generative producer tokens for building memory; embedding and provider user-provisioning setup are excluded.
- **Retrieval latency** — time spent on the provider's memory-query request.
- **Indexing time** — time from the first history write to query readiness.

OAMB fixes questions, model roles, answer/judge policy, and comparison settings before execution. Providers retain their native storage and indexing behavior. Retries, failures, partial ingestion, costs, and unavailable measurements remain visible; there is no universal combined score. Conversation retrieval permits query embedding but disables generative query rewriting, reflection, and reranking.

## Datasets

| Dataset | Evaluation coverage | Execution workflow | Scoring |
|---|---|---|---|
| LongMemEval S, full LME-500 | 500 questions | Native OAM with [the LME-500 configuration](configs/oam-lme500.yml) | Category-specific correctness judgments |
| Chat Memory Benchmark 1.0 (Chinese) | 714 questions across six user histories | [Recalculate the recorded results](eval_results/chat-memory-20261218/README.md#4-recompute-the-results) | Whole answers passed out of 714 |
| BEAM-10M | 10 complete conversations, 200 questions across ten categories | Native OAM with [the BEAM-10M configuration](configs/oam-beam10m.yml) | Mean rubric-item score per question, then an equally weighted mean across questions |

BEAM covers abstention, contradiction resolution, event ordering, information extraction, instruction following, knowledge updates, multi-session reasoning, preference following, summarization, and temporal reasoning. Its mean rubric score is separate from the fraction of questions scoring at least 0.5.

Download LongMemEval S with `./scripts/download/longmemeval.sh`. Run `./scripts/download/beam10m.sh` to download the pinned official BEAM-10M Parquet shards and export `datasets/beam/10m.json` with the campaign's exact JSON serialization and SHA-256. Both helpers preserve existing mismatched files and reject them. Downloaded datasets remain outside Git; see [dataset provenance](DATASETS.md).

Use the [native OAM guide](docs/native-oam.md) to prepare an isolated deployment and run LME-500 or BEAM-10M through `./precheck.sh --oam` followed by `./run.sh --oam`. Synthetic diagnostic configurations are available for both datasets. The saved [LME-500](eval_results/lme500-20261122/README.md) and [BEAM-10M](eval_results/beam10m-20261127/README.md) reports identify the settings used for the published scores.

## Provider versions

The OAM pin below is for the native development-image workflow.

| Provider | Release | Source commit |
|---|---|---|
| Open Agent Memory (OAM) | Main source (0.2.1 product metadata) | `6861175c2a40a9792a5cd207c13351945cdc4acf` |

### OAM development image

Build the OAM development image from a checkout containing the exact final main commit:

```bash
./provider-services/oam/build-image.sh /path/to/open-agent-memory 6861175c2a40a9792a5cd207c13351945cdc4acf
docker run --rm oamb/oam:source-6861175c2a40 --version
```

The build uses committed source and the OAM lockfile, excluding local uncommitted files. The resulting local image is a development snapshot, not the published release image. A working OAM deployment still requires an isolated PostgreSQL database, appropriate credentials and configured model services. Use the [native OAM setup and execution guide](docs/native-oam.md) for isolated PostgreSQL/API/worker preparation, input and model binding checks, checkpoints and resume.

The evaluation overrides in `provider-services/oam/` configure LME-500 for the shared `small` vector index and BEAM-10M for `large` per-user indexes. Both disable Insights and Profile and select low extraction reasoning. The evaluator must request fast recall for LME and normal recall for BEAM; these modes are request parameters, not index settings. Other settings come from the image's canonical OAM configuration and must be checked against the historical protocol before claiming a matched rerun.

The historical evaluations used Qwen3 embedding with a 32K-token input limit and OAM's approximate tokenizer. The current Qwen3 profile uses the bundled model tokenizer for embedding-bound passage packing, with a 32,768-token input limit. OAM uses `o200k_base` via `toktok-rs` for general counting.

Current OAM supports `o200k_base`, `cl100k_base`, the legacy `oam-unicode-quarter-v1` counter and model-specific `tokenizer_json` assets for ingestion packing via `tokenizer.type`. Embedding admission has its own `models.embedding.tokenizer` setting: `auto` selects the matching tokenizer for recognized OpenAI and Qwen3-Embedding model names; `openai` explicitly selects `cl100k_base`, and `qwen` selects a bundled Qwen3-Embedding tokenizer; prefer `auto` with a recognized model name to select the correct variant. A tokenizer object can instead select a custom `tokenizer_json` asset.

The pinned development image includes these automatic embedding profiles and the `openai`/`qwen` options. Configure `models.embedding.max_input_tokens`, `max_request_tokens` and `max_request_items` to match the service, and verify the embedding dimension. If no supported counter matches the model, treat the count as an approximation and allow a safety margin; it cannot guarantee that input fits the provider's limit. Changing the embedding model or tokenizer may change chunking, embeddings and results, so report it rather than presenting the rerun as identical to the historical campaign.

The native BEAM workflow provisions a dedicated index after each conversation's embedded search units exist, then proceeds to retrieval, answering and judging. Small synthetic samples have exercised real ingestion, recall, answering, judging and offline HTML inspection; they are separate from historical and full-dataset results. See the [workflow guide](docs/native-oam.md) for exact commands, artifact boundaries and current limitations.

## Evaluate OAM on LME-500, BEAM-10M, and LegalBench-RAG mini

The LegalBench-RAG mini campaign used a separate document retrieval protocol. See its [evaluation report](eval_results/legalbench-ragmini-20261125/README.md) and [dataset setup](DATASETS.md#legalbench-rag-mini).

For LME-500 and BEAM-10M, follow the [native OAM setup guide](docs/native-oam.md) to build the OAM image, configure model endpoints in private `.env.oam`, and start a separate isolated deployment for each dataset. Build the product image from an OAM checkout and run the evaluation from this repository.

Choose [DeepSeek Flash max](configs/oam-lme500.yml) or [MiniMax M3.1 Flash native adaptive](configs/oam-lme500-minimax-native-adaptive.yml) for LME answers; both use DeepSeek Flash high-effort judging. BEAM also uses DeepSeek Flash max-effort answers. Extraction remains operator-configured with low reasoning; the recorded query embedding is Qwen3-Embedding-0.6B with 1,024 dimensions. Copy [.env.oam.example](.env.oam.example) to private `.env.oam` and configure the shared scoring endpoint/key and each role's model. The scoring endpoint must serve both selected models. Set request names in the selected YAML when they differ from its defaults. Model strings pass through unchanged.

After preparing the inputs and the two deployments, run the full configurations below. These commands make billable calls. Replace the client environment paths with those printed by your two deployments.

```bash
./precheck.sh --oam configs/oam-lme500-minimax-native-adaptive.yml \
  --env-file outputs/oam-services/lme-example/client.env \
  --output outputs/oam-lme500
./run.sh --oam outputs/oam-lme500

./precheck.sh --oam configs/oam-beam10m.yml \
  --env-file outputs/oam-services/beam-example/client.env \
  --output outputs/oam-beam10m
./run.sh --oam outputs/oam-beam10m
```

Each output directory contains `report.html`, `summary.json` and retained per-question evidence. Resume an interrupted evaluation with `./run.sh --oam <output-directory> --resume`. Use the corresponding `*-smoke.yml` configuration with a fresh output directory for a small synthetic diagnostic before a full run.

Resume reuses completed answers and judgments and continues unfinished work. Complete responses and failed or ambiguous attempts remain saved. See [configuration and resume](docs/native-oam.md#3-full-datasets-and-resume).

[LME-60 comparison](docs/lme60.md) covers Hindsight, Mem0, and OpenViking.

## Acknowledgments

Thank you to Vectorize's [Agent Memory Benchmark (AMB)](https://github.com/vectorize-io/agent-memory-benchmark) and its contributors for publishing their evaluation harness, methodology, prompts, and results. AMB was an important reference for OAMB's evaluation workflow and design. OAMB is independently implemented.

We thank [Ornn8 and the Chat Memory Benchmark contributors](https://github.com/Ornn8/chat-memory-benchmark/tree/bf16944da69146644d87984f2772f1256a974354) for publishing the Chinese conversations, grading criteria and reference results.

We also thank the [LongMemEval authors](https://github.com/xiaowu0162/LongMemEval) for the dataset and judge rubrics, and the [Hindsight](https://github.com/vectorize-io/hindsight), [Mem0](https://github.com/mem0ai/mem0), and [OpenViking](https://github.com/volcengine/OpenViking) communities for their open-source memory systems. Directly reused prompt materials retain their [source attribution and notices](prompt-packs/README.md).

## Project policies

See [Security](SECURITY.md), [Dataset provenance](DATASETS.md), and [Third-party components](THIRD_PARTY.md).

OAMB is licensed under [Apache-2.0](LICENSE). Datasets and third-party artifacts retain their own licenses.
