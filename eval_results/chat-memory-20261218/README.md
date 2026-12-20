# Chat Memory Benchmark 1.0 (Chinese) · December 18, 2026

## Overview

Open Agent Memory (OAM) scored **93.42% (667/714)** on Chinese conversations from six simulated users. This incremental result combines 710 original outcomes with four targeted rechecks after retrieval fixes. The evaluation spanned development builds and predates OAM 0.3.5.

| System | Whole answers passed | Accuracy | Judge |
| --- | ---: | ---: | --- |
| OAM, December development builds | 667/714 | 93.42% | DeepSeek Flash |
| [OpenViking 0.5.2.1](https://github.com/volcengine/OpenViking/tree/f5e6203033a13469c3d9a937f2ca39492ea69c51) | 555/714 | 77.73% | Codex, initial grades |
| [Hindsight 1.2.0](https://github.com/vectorize-io/hindsight/tree/34a138684a899b6ec34175f7a2b633860466d289) | 513/714 | 71.85% | Codex, initial grades |

All 714 question IDs match both [published answer sets](https://github.com/Ornn8/chat-memory-benchmark/blob/bf16944da69146644d87984f2772f1256a974354/results/answers/README.md). The benchmark maintainers tested OpenViking and Hindsight separately. OpenViking read snapshots at each cutoff. Hindsight used native recall on cloned memory banks. Both used DeepSeek for answers and supplied up to six recent turns. Judges and retrieval settings differed, and the exact answer model configurations are incomplete. The scores alone cannot isolate the effect of the memory engine. [November 4 results](https://github.com/Ornn8/chat-memory-benchmark/blob/bf16944da69146644d87984f2772f1256a974354/results/2026-11-04.md) · [Tested configurations](https://github.com/Ornn8/chat-memory-benchmark/blob/bf16944da69146644d87984f2772f1256a974354/docs/tested-configurations.md)

[Per-question scores and timings](scores.csv) · [Recorded settings](run-config.json) · [Dataset and license](../../DATASETS.md#chat-memory-benchmark-10-chinese)

## 1. Scoring method

The [benchmark](https://github.com/Ornn8/chat-memory-benchmark/tree/bf16944da69146644d87984f2772f1256a974354) awards one point when the whole answer meets every required fact and passes the factuality, relevance and privacy checks. Each question counts once. Two judgments remained invalid after eight attempts each. Both earned zero points and stayed in the denominator.

| OAM result | Passed | Graded misses | No valid judgment | Accuracy |
| --- | ---: | ---: | ---: | ---: |
| Original campaign | 663 | 49 | 2 | 92.86% |
| With four credited recoveries | 667 | 45 | 2 | 93.42% |

We reviewed the original misses and credited the first valid answer and judgment when a retrieval fix supplied previously missing evidence. The original questions, recent turns, answer instructions and rubrics stayed fixed.

| Question ID | Evidence recovered |
| --- | --- |
| `P12-NEW-005/d03` | A later quotation and a request to hold production, linked to an earlier measurement |
| `P12-NEW-005/d45` | The same update when only keyword search found the earlier measurement |
| `P14-CASE-added-story/d15` | The complete message that replaced a white flower with a blank ticket |
| `P17-CASE-008/d15` | The assistant’s proposed revision to a ferry story |

The three-day quotation check used an index with three later turns. All returned evidence was eligible at the original cutoff, and replaying the original search records reproduced the corrected context. The other three checks reused original search candidates. A separate retrieval comparison across all 714 questions used indexes containing later history and contributed no grades.

We retained all other outcomes, including both missing judgments. Targeting known misses can overstate gains if fixes introduce regressions elsewhere. We did not regenerate and grade all answers on a single corrected build.

## 2. Accuracy by delay

The 714 questions cover 190 cases. A case can appear at several delays after the last relevant mention. At 45 days, OAM passed 151 of 167 questions (90.42%).

| Delay | Questions | Original OAM | Reported OAM | OAM accuracy | OpenViking | Hindsight |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Same day | 189 | 177 | 177 | 93.65% | 142 | 164 |
| 3 days | 184 | 173 | 174 | 94.57% | 142 | 142 |
| 15 days | 174 | 163 | 165 | 94.83% | 133 | 108 |
| 45 days | 167 | 150 | 151 | 90.42% | 138 | 99 |
| All | 714 | 663 | 667 | 93.42% | 555 | 513 |

## 3. Retrieval and indexing

OAM indexed each user’s exchanges in chronological order with the v14 extraction prompt. Fast retrieval combined overlapping Chinese character pairs with Qwen3-Embedding-0.6B semantic search under a 12,000-token limit. Profile and Insights were disabled. DeepSeek Flash used low reasoning effort for extraction and maximum effort for answering and judging in separate requests. The answer model also saw up to six recent exchanges.

| Original campaign measurement | Value |
| --- | ---: |
| Mean retrieved history | 10,768 tokens |
| Mean complete answer input | 12,118 tokens |
| Median retrieval time | 197.2 ms |
| 95th percentile retrieval time | 278.8 ms |
| Estimated unrelated share of retrieved text | 41.71% |

Only the first response per question supplied evidence for answering. Two further requests measured latency. All 2,142 timings include query embedding and exclude answer generation. The published baselines provide no comparable timings.

The service signaled partial readiness on 707 first reads. We used the returned contexts unchanged. Two writes on the longer timeline had incomplete extraction, one after native retries and one after reaching the source budget. Reviewers found complete supporting evidence in 691 contexts, partial evidence in 16 and none in six. One assessment was uncertain. Readiness and evidence coverage measure different things.

Across three indexes with overlapping histories, active indexing took 4.44 hours and used 30,071,002 reported generation tokens. The time sums non-overlapping write intervals within each index. Tokens include reported reasoning and retries and exclude embeddings. Thirteen indexing requests lacked usage data.

## 4. Recompute the results

The [CSV](scores.csv) follows the upstream exam order. Each row preserves the original verdict and the reported score. The four rows with `original_verdict=miss` and `reported_pass=1` identify the credited rechecks. All token counts, readiness flags and timings refer to the original campaign. A value of 1 in `partial_readiness` marks a partial first read.

Run this from the repository root using Python 3. It reads only the saved scores and requires no credentials, model calls or dataset download.

```bash
python3 - <<'PY'
import csv
import math
import statistics

with open("eval_results/chat-memory-20261218/scores.csv", newline="") as stream:
    rows = list(csv.DictReader(stream))
assert len(rows) == len({r["question_id"] for r in rows}) == 714
original = sum(r["original_verdict"] == "pass" for r in rows)
reported = sum(int(r["reported_pass"]) for r in rows)
print(f"Original {original}/714 ({original / 714:.2%})")
print(f"Reported {reported}/714 ({reported / 714:.2%})")
samples = sorted(float(r[f"recall_{n}_ms"]) for r in rows for n in (1, 2, 3))
p95 = samples[math.ceil(0.95 * len(samples)) - 1]
print(f"Median {statistics.median(samples):.1f} ms, p95 {p95:.1f} ms")
PY
```

This bundle supports offline aggregation. The historical evaluation used a separate workflow. The OAMB native runner has no Chat Memory preset. Replaying retrieval and judging would require the original indexes, model responses and development builds.
