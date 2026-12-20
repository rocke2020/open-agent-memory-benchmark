# Evaluation Results

Keep one final published result bundle per dataset. OAM evaluation is the primary workflow. The three-provider LME-60 screen is a separate runnable comparison. Older campaigns and their artifacts remain available in Git history.

| Workload | Published content |
| --- | --- |
| [LongMemEval S, November 22](lme500-20261122/) | **476/500 (95.2%)**, Fast FTS+BM25, 8,000-token limit, 7,989.54 mean tokens, with [500 per-question scores](lme500-20261122/scores.csv) |
| [Chat Memory Benchmark 1.0 (Chinese), December 18](chat-memory-20261218/README.md) | **667/714 (93.42%)** across six user histories. Fast retrieval with a 12,000-token limit. Includes [per-question scores and timings](chat-memory-20261218/scores.csv), [run settings](chat-memory-20261218/run-config.json) and published OpenViking and Hindsight comparisons. |
| [BEAM-10M, November 27](beam10m-20261127/) | OAM **84.49% mean rubric credit, 178/200 passes**, 12,000-token cap, 11,973.425 mean saved context tokens. Includes [experimental-run and replay outcomes](beam10m-20261127/scores.csv), published baselines and a matched Past.dev replay |
| [LegalBench-RAG mini, November 25 UTC](legalbench-ragmini-20261125/) | Retrieval metrics on 776 questions over 714 documents, with [per-query scores](legalbench-ragmini-20261125/scores.csv). OAM **88.45%** vs published Hindsight **87.22%** character Recall@5. Mean AMB context 3,702 vs 3,821 tokens. |
| [ViDoRe V3 Finance English, November 29](vidore-v3-finance-en-20261129/report.md) | Page retrieval on 309 queries per format and 2,942 pages. At the 8,000-token evidence cap, OAM led published Hindsight by **0.609 combined points** on Markdown and **0.526** on PDF, with lower caller p95 in both formats. Includes [recorded settings](vidore-v3-finance-en-20261129/run-config.json) and offline scoring. On the 293 queries per format outside the development set, Hindsight led on the combined score and OAM still had lower caller p95. |

Run pages link the recorded settings and available per-question evidence for their specific campaigns. Historical reports mark missing settings and distinguish recomputing scores from running retrieval or generation again. Ongoing runs belong under ignored `outputs/`. Downloaded datasets remain under ignored `datasets/`.
