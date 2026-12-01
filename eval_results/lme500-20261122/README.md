# LME-500 · 476/500 with Fast FTS+BM25 at 8k

## Overview

OAM scored **476/500 (95.2%)** on LongMemEval S with an **8,000-token context limit** and **7,989.54 mean context tokens** across all 500 questions. Mean context fell **29.8%** from the earlier 18k evaluation. The run reused L1 indexes built with DeepSeek Flash extraction. MiniMax M3.1 Flash answered and judged with native adaptive reasoning. [Per-question scores and context counts](scores.csv)

| Metric | Fast FTS+BM25 (8k) |
| --- | ---: |
| Accepted answers | **476/500 (95.2%)** |
| Context limit | **8,000 tokens** |
| Mean rendered context | **7,989.54 tokens** |
| Observed context range | 7,693–8,000 tokens |
| Total rendered context | 3,994,771 tokens across 500 contexts |

## 1. Retrieval and scoring

Fast recall uses PostgreSQL full-text search (FTS) to match query terms. The evaluated lexical ranker adds owner-local BM25 to **2 × `ts_rank_cd`**. BM25 weights terms by their rarity within an owner's indexed memory and adjusts for term frequency and document length. PostgreSQL's cover-density score rewards nearby query terms. The adapter preserves strict-match priority, protected literal anchors, and fusion with dense retrieval.

| Setting | Recorded value |
| --- | --- |
| Memory and query | Retained L1 indexes, complete original query, saved 1,024-dimensional query vector |
| Lexical ranking | Whole-query matching, BM25 `k1=1.2` and `b=0.75`, plus positional cover density |
| Candidate limits | 64 per channel, 128 fused, 36 source seeds, up to 96 final results per pool, 96 temporal nodes |
| Evidence | `user_fact_exchange` partial-match gate, complete required source bodies, original chunks, adjacent user context within 1,000 characters |
| Context count | `o200k_base` on the rendered recall text |
| Optional paths | Entity-semantic and causal graph expansion, Insights and reranker disabled. Profile omitted from recall requests. |
| Answer and judge | `minimax-m3.1-flash`, native adaptive reasoning, `reasoning_split: true`, text output |
| Scoring | Original fixed golds, AMB answer and category-judge templates, first usable explicit boolean verdict |

The run reused two compatible pilot answer and judge pairs. One judge returned six responses without a usable boolean for `gpt4_7ca326fa`. The same judge request succeeded through a second route and supplied the accepted verdict. Scoring used 1,029 calls including retries and reused pairs, with 4,998,133 reported total tokens and 325,110 reasoning tokens within output. Billing was unverified. [Pinned AMB template source](https://github.com/vectorize-io/agent-memory-benchmark/blob/7021c59c3497d1dd08d61f12fa4629be983fcfb1/src/memory_bench/dataset/longmemeval.py)

The benchmark adapter ranked retained OAM indexes in an isolated clone. Fresh indexing time and generation usage were outside this run. Exact retrieval replay requires the campaign-specific adapter, frozen runtime and retained index state. The native OAMB workflow uses its own prompt templates. [Native workflow](../../docs/native-oam.md)

## 2. Earlier 18k comparison

The November 17 Normal FTS archive reported **476/500**, with 497 judged answers and three disputed-reference cases carried as incorrect. Follow-up judging accepted two of the three, bringing the completed historical comparison to **478/500 (95.6%)** and **11,375.12 mean context tokens** across all 500 IDs. The 8k run accepted eight answers that failed the completed 18k comparison, lost ten, and shared fourteen incorrect judgments. [November 17 archive](../lme500-20261117/README.md)

| Question cohort | Fast FTS+BM25 (8k) | Completed Normal FTS comparison (18k) |
| --- | ---: | ---: |
| Hard100, first 30 | 25/30 | 26/30 |
| Hard100, next 30 | 21/30 | 24/30 |
| Hard100, final 40 | 37/40 | 35/40 |
| Remaining 400 | 393/400 | 393/400 |
| Total | **476/500** | 478/500 |

Hard100 is the predefined 100-question subset, split into three batches. The remaining 400 questions form its complement. The three 18k follow-up rows are `0a995998` (accepted, 9,438 tokens), `370a8ff4` (rejected, 12,228 tokens), and `dd2973ad` (accepted, 13,223 tokens). The other 497 rows retain their archived results. The 8k versus 18k accuracy comparison changed the ranker, recall level, and context cap together.

In a separate paired retrieval check, the 8k FTS+BM25 ranker and plain FTS used the same cap, retained indexes and query vectors for three passes per question. Across the four cohorts, the highest cohort p95 ratio for lexical retrieval was 0.99× plain FTS, including repeat-pass measurements. The highest repeat-pass end-to-end recall p95 ratio was 1.03×. The timings exclude live embedding requests. The first cohort ran over loopback HTTP and the later cohorts through the in-process API route. The plain FTS arm supplied retrieval and evidence checks at 8k. The 18k run supplied the accuracy comparison.

## 3. Published Hindsight comparison

The recorded Hindsight run scored **473/500 (94.6%)** and averaged **43,124.55 saved formatted context tokens** on the same questions, fixed golds and AMB prompt templates. OAM's recorded 8k run scored **0.6 percentage points higher** with **81.47% fewer saved formatted context tokens**, using `o200k_base` for both counts. These are end-to-end results with different answer models, judge models and memory pipelines. Hindsight's public archive includes formatted text for counting, while its answer template can use raw recall JSON when available. [Pinned Hindsight result](https://github.com/vectorize-io/agent-memory-benchmark/blob/7021c59c3497d1dd08d61f12fa4629be983fcfb1/outputs/longmemeval/hindsight/rag/s.json.gz) · [Counting method](../lme500-20261117/README.md#3-context-latency-and-recorded-hindsight-comparison)

## 4. Inspect the result

The [score table](scores.csv) contains one row per original question ID, with its scoring cohort, binary verdict (`1` for accepted and `0` for rejected), rendered context token count, and SHA-256 hashes of the exact context text and saved scoring record. Sum `correct` and average `context_tokens` to recompute the headline. The 24 rejected rows comprise 17 Hard100 questions and seven from the remaining 400. The CSV SHA-256 is `edb0058b682a66f4cca30201fc0468b1991907c167cc3c469e8d3c16186993d1`.

The cleaned LongMemEval S dataset revision is `98d7416c24c778c2fee6e6f3006e7a073259d48f` and its SHA-256 is `d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442`. Context token counts and verdicts were checked against the saved records. Whole-context relevance review covers 400 of the 500 questions. [Dataset provenance](../../DATASETS.md)
