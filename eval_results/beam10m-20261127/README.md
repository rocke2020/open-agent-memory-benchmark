# BEAM-10M evaluation, November 27, 2026

## Overview

OAM scored **84.49% mean rubric credit and passed 178/200 questions** with a **12,000-token retrieval context cap**. Past.dev’s capped replay scored **80.54% with 172/200 passes**, a difference of **3.95 percentage points**. BEAM-10M covers 200 questions across ten conversations of about ten million tokens each. Mean rubric credit averages the fractional question scores. A pass requires a score of at least 0.5. [Pinned BEAM-10M dataset](https://huggingface.co/datasets/Mohammadta/BEAM-10M/tree/9b2096193fe74e2837e4713e483351e19817773c)

## 1. OAM results and published baselines

| Result, 200 questions each | Mean rubric credit | Passes | Mean saved answer context, `o200k_base` |
| --- | ---: | ---: | ---: |
| OAM | **84.49%** | **178/200** | **11,973.425** |
| OAM with experimental source recovery | 85.24% | 179/200 | 11,972.66 |
| Past.dev published result | 85.03% | 179/200 | 10,467.45 |
| Hindsight published AMB result | 64.08% | 147/200 | 27,373.25 |

All runs cover the full 200-question split. DeepSeek Flash extracted memory facts during OAM indexing with low reasoning effort. OAM used Past.dev's pinned answer and judge prompts, rubrics, and scoring rules, with adaptive MiniMax M3.1 Flash answering and judging. For the experimental run, saved context ranged from **11,220 to 12,000** tokens. The experimental guard could replace optional context with a missing original user passage under the same cap. The run used L1 facts and original passages with L2 and Profile disabled. Each of the 20 knowledge-update questions used its benchmark time cutoff. [Pinned Past.dev answer prompts](https://github.com/pastdotdev/benchmarks/blob/b3971de539aac109448f00ca124b023f2a89a7cb/beam/exabase_prompts.py) · [Pinned scorer](https://github.com/pastdotdev/benchmarks/blob/b3971de539aac109448f00ca124b023f2a89a7cb/beam/scoring.py)

Past.dev's published GPT-5.6 Luna run scored **85.03% and 179/200**, so the experimental OAM result was **0.21 percentage points higher with the same pass count**. To reproduce the published-run context count, serialize each of the 200 saved `recall` objects as compact JSON with Unicode preserved, then count each string with `tiktoken` 0.14.0 using `o200k_base.encode_ordinary`. This gives 2,093,489 tokens in total and a range of 8,086–16,318. Past.dev's 8,000-token recall setting applies to evidence returned by its hosted service, while the measured answer context includes serialization and metadata. [Published Past.dev summary](https://github.com/pastdotdev/benchmarks/blob/b3971de539aac109448f00ca124b023f2a89a7cb/beam/results/10m/summary.json) · [Saved Past.dev rows](https://github.com/pastdotdev/benchmarks/blob/b3971de539aac109448f00ca124b023f2a89a7cb/beam/results/10m/results.jsonl) · [Context serialization](https://github.com/pastdotdev/benchmarks/blob/b3971de539aac109448f00ca124b023f2a89a7cb/beam/run.py)

DeepSeek Flash and MiniMax M3.1 Flash are among the lowest-priced vision-language models. [DeepSeek models and pricing](https://api-docs.deepseek.com/quick_start/pricing/) · [MiniMax model card](https://huggingface.co/MiniMaxAI/MiniMax-M3.1-Flash)

The accepted experimental-run judgment awarded half credit on one question whose answer mentioned the expected value alongside a different conclusion. Removing that half credit in a sensitivity check gives **84.99% and 179/200**.

Against Hindsight's historical Agent Memory Benchmark (AMB) result, the experimental OAM run scored **21.16 percentage points higher, passed 32 more questions, and used 56.26% fewer saved context tokens on average**. This comparison spans different prompts, answer and judge models, and memory pipelines. Hindsight used Gemini 3.1 Pro Preview for answering and Gemini 2.5 Flash Lite for judging. [Pinned Hindsight archive](https://raw.githubusercontent.com/vectorize-io/agent-memory-benchmark/5d5e8dbe56f140ad982ae61cbd73f43e100de706/outputs/beam/hindsight/single-query/10m.json.gz)

## 2. Matched Past.dev replay

The matched replay paired experimental OAM retrieval with capped Past.dev retrieval. Both arms used the same 200 questions, pinned Past.dev prompts, rubrics and scorer, adaptive MiniMax M3.1 Flash for answers and judges, and a 12,000-token answer-context cap. The Past.dev arm replayed saved recall, keeping the longest prefix of complete ranked records whose serialized context fit the cap. [Pinned scorer](https://github.com/pastdotdev/benchmarks/blob/b3971de539aac109448f00ca124b023f2a89a7cb/beam/scoring.py) · [Archived recall rows](https://github.com/pastdotdev/benchmarks/blob/b3971de539aac109448f00ca124b023f2a89a7cb/beam/results/10m/results.jsonl)

| Matched replay | Mean rubric credit | Passes | Mean saved answer context, `o200k_base` |
| --- | ---: | ---: | ---: |
| OAM Normal with experimental source recovery | **85.49%** | **180/200** | 11,972.66 |
| Past.dev saved recall, capped replay | 80.54% | 172/200 | 10,141.54 |

The experimental OAM replay scored **4.95 percentage points higher with eight more passes**, using **1,831.12 more context tokens per question on average** based on the displayed means. The replay retained the experimental run's OAM contexts. One OAM question crossed the pass threshold in replay when the judge awarded partial credit. The replay and the original Past.dev publication used different scoring-model setups and context limits. Context counts describe the memory text shown to the answer model and exclude the rest of the prompt and provider framing.

The pinned event-ordering prompt includes the reference order. Excluding its 20 questions leaves **84.34% and 160/180** for OAM and **78.63% and 152/180** for capped Past.dev. [Pinned event-ordering prompt](https://github.com/pastdotdev/benchmarks/blob/b3971de539aac109448f00ca124b023f2a89a7cb/beam/exabase_prompts.py#L37-L46)

## 3. Evidence availability

The 84.49% headline combines 199 verified OAM scores with the final question, whose saved answer context was byte-identical with and without experimental source recovery. For this result, the `oam_baseline_context_tokens` column in [scores.csv](scores.csv) sums to 2,394,685 saved answer-context tokens across 200 questions, averaging 11,973.425 tokens. The [200 per-question outcomes](scores.csv) provide experimental OAM and matched-replay scores and saved context counts. All 5,281 source operations completed direct indexing and semantic linking. Of those, 5,213 recorded partial extraction coverage. The standard native OAMB workflow requires complete extraction. Raw per-question OAM contexts, model receipts and the experimental capture harness are unavailable in this repository. [Standard native scoring profile](../../docs/native-oam.md)

[Download the experimental run configuration](run-config.json). This historical backfill records known settings and explicit unknowns; it is not a runnable configuration or evidence of a fresh evaluation.

The CSV records the 85.24% experimental run in `formal_oam_score` and the two replay arms in `matched_oam_score` and `matched_pastdev_score`. All three columns cover the same questions. Formal context and result hashes identify omitted evidence and cannot reconstruct it. From the repository root, recompute mean rubric credit (percent) and passes with:

```bash
python3 - <<'PY'
import csv
with open("eval_results/beam10m-20261127/scores.csv") as f:
    rows = list(csv.DictReader(f))
for arm in ("formal_oam", "matched_oam", "matched_pastdev"):
    scores = [float(r[arm + "_score"]) for r in rows]
    print(arm, len(scores), 100 * sum(scores) / len(scores), sum(s >= 0.5 for s in scores))
PY
```
