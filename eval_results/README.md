# Evaluation Results

Published OAMB results are grouped by evaluation workload. OAM evaluation is the primary workflow; the three-provider LME-60 screen is a separate comparison.

| Workload | Published content |
| --- | --- |
| [LongMemEval S, November 22](lme500-20261122/) | **476/500 (95.2%)**, Fast FTS+BM25, 8,000-token limit, 7,989.54 mean tokens, with [500 per-question scores](lme500-20261122/scores.csv) |
| [BEAM-10M, November 27](beam10m-20261127/) | OAM **85.24% mean rubric credit, 179/200 passes**, 12,000-token cap, 11,972.66 mean context tokens, with published baselines and a matched Past.dev replay |
| [BEAM-10M, November 19](beam10m-20261119/) | OAM 78.23% vs published Hindsight 64.08% mean rubric credit, with [200 paired outcomes](beam10m-20261119/scores.csv) |
| [LegalBench-RAG mini, November 25 UTC](legalbench-ragmini-20261125/) | Retrieval-only aggregate results on 776 questions over 714 documents. OAM **88.45%** vs published Hindsight **87.22%** character Recall@5. Mean AMB context 3,702 vs 3,821 tokens. |
| [ViDoRe V3 Finance English, November 29](vidore-v3-finance-en-20261129/report.md) | Page retrieval on 309 queries per format and 2,942 pages. At the 8,000-token evidence cap, OAM led published Hindsight by **0.609 combined points** on Markdown and **0.526** on PDF, with lower caller p95 in both formats. On the 293 queries per format outside the development set, Hindsight led on the combined score and OAM still had lower caller p95. |
| Historical LME-500 | [November 17 Normal FTS, 18k](lme500-20261117/) and [earlier paired run](lme500/), with offline reports and per-question evidence |
| [Earlier BEAM-10M saved-context replay](beam10m/) | [Offline report](beam10m/report.html) and compressed per-question evidence |
| [LME-60](lme60/) | Complete saved Hindsight, Mem0 and OpenViking comparison snapshots and offline report |

Each workload retains its own run identities, evaluated product versions, model settings and provenance. Ongoing runs belong under ignored `outputs/`; downloaded datasets remain under ignored `datasets/`. Organizing these entries does not rerun an evaluation.

Download a linked `report.html` and open it directly in a browser. Each file embeds the available saved answer contexts, outcomes, references and judgments, with category, search and outcome filters. Links to receipt archives require the adjacent evidence files.

To rebuild the earlier HTML reports from the published shards without evaluation calls, run `PYTHONPATH=src uv run python scripts/build_historical_reports.py eval_results/lme500 eval_results/beam10m` from the repository root.
