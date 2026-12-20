# Dataset Policy

Repository scripts fetch frozen LongMemEval S and BEAM-10M inputs into ignored `datasets/` and reject bytes that do not match their pinned SHA-256 values. Published evidence under `eval_results/` may include selected question content needed to audit a report when the upstream license permits redistribution.

**Native OAM evaluates full LME-500 and BEAM-10M. This is OAMB's primary task.** Use the [native OAM guide](docs/native-oam.md) to prepare and run these evaluations.

The secondary task is the separate Hindsight, Mem0 and OpenViking provider comparison using the balanced LME-60 selection from LongMemEval S: ten questions from each of six types, with the same ordered 60-question manifest for every provider. See the [LME-60 comparison workflow](docs/lme60.md).

For the bundled `--resources` command, see the [Resource runner guide](docs/resources.md) for its dataset and setup.

OAMB does not treat benchmark data as project-owned source code. Every dataset binding must identify its authoritative source, exact revision, file hashes, license, redistribution policy, and any required local download procedure.

Raw, downloaded, restricted, or bulk datasets stay outside Git by default. Small generated or license-compatible fixtures and versioned evaluation evidence may be tracked when they are necessary for reproducibility and contain no restricted expression. Published LongMemEval evidence retains its upstream MIT notice.

Derived manifests preserve source row and question ordinals, repeated raw IDs, nested answer values, and provenance. They never modify, deduplicate, or relabel the immutable source dataset. External historical evidence remains external and cannot be converted into OAMB-native execution evidence.

The distributed historical evidence pack is a small factual projection, not a benchmark dataset or a native run capsule. It retains ordered case identifiers, categories, verdicts, producer-formatted context-token counts, retrieval time, and pinned source provenance while excluding questions, answers, contexts, reasoning, and raw responses. Its compatibility with OAMB-native runs remains `unknown`.

## Download benchmark inputs

The scripts resolve immutable Hugging Face revisions through the locked `download` dependency group, install files atomically, and refuse to overwrite an existing mismatched path.

Run from the repository root:

```bash
./scripts/download/longmemeval.sh
./scripts/download/beam10m.sh
```

The first command installs the LongMemEval S file at revision `98d7416c24c778c2fee6e6f3006e7a073259d48f` under `datasets/longmemeval-cleaned/`, with `REVISION` and `SHA256SUMS` manifests generated only after the requested file passes its pinned checksum.

BEAM-10M comes from [Mohammadta/BEAM-10M](https://huggingface.co/datasets/Mohammadta/BEAM-10M) at revision `9b2096193fe74e2837e4713e483351e19817773c`. The helper downloads the two pinned `data/10M-*.parquet` shards and exports rows in shard order using AMB's standard-library JSON serialization. It verifies the resulting `datasets/beam/10m.json` against campaign SHA-256 `c16643a7cc7d93c1ed5509568cdd9e4c387dcd60414e68dde740b54064e68ba8`, preserving nested fields and original questions. The Parquet download is about 344 MB and the JSON export about 1.03 GB; both remain outside Git. The full dataset is not redistributed with OAMB. BEAM evidence retains its upstream CC BY-SA 4.0 terms and attribution. LongMemEval evidence retains the upstream MIT notice. The final published bundles are listed in [Evaluation Results](eval_results/README.md); older artifacts remain in Git history. Repeated downloads reuse verified output unchanged; a mismatched destination is preserved and rejected.

## Chat Memory Benchmark 1.0 (Chinese)

The [December 18 evaluation](eval_results/chat-memory-20261218/README.md) covers all 714 questions from six simulated users in [Ornn8’s frozen release](https://github.com/Ornn8/chat-memory-benchmark/tree/bf16944da69146644d87984f2772f1256a974354). Each question specifies a user, a time and a history cutoff. The [release manifest](https://github.com/Ornn8/chat-memory-benchmark/blob/bf16944da69146644d87984f2772f1256a974354/datasets/natural-timegrid-20261101-v2/manifest.json) pins the exam, six conversation histories, answer key and verifier. The SHA-256 of `exam-inputs.jsonl` is `584e1acd8f2dc334be5859e31e689f9e684f24be88e6d9c808318698c4ea6c63`.

The [score table](eval_results/chat-memory-20261218/scores.csv) contains question IDs, outcomes and measurements. You can [recalculate the scores](eval_results/chat-memory-20261218/README.md#4-recompute-the-results) without downloading the dataset. To inspect the original inputs, use a checkout of revision `bf16944da69146644d87984f2772f1256a974354` and run `python3 datasets/natural-timegrid-20261101-v2/read_exam.py --verify-all` from its root. Keep downloaded inputs, answer keys and model outputs outside Git. The upstream project is [MIT licensed](https://github.com/Ornn8/chat-memory-benchmark/blob/bf16944da69146644d87984f2772f1256a974354/LICENSE), copyright 2026 Ornn8.

## ViDoRe V3 Finance English

The published OAM document retrieval evaluation uses all 309 English queries per format and their graded page relevance judgments across 2,942 pages from six annual reports. It compares Markdown and PDF page retrieval using native Normal recall with an 8,000-token evidence cap. [Official Finance English dataset card](https://huggingface.co/datasets/vidore/vidore_v3_finance_en) · [Evaluation method and results](eval_results/vidore-v3-finance-en-20261129/report.md)

Keep the downloaded corpus and annotations outside Git. Finance English annotations and relevance judgments are CC BY 4.0. Source PDFs and their parsed text follow the respective publishers' terms. [Dataset license](https://huggingface.co/datasets/vidore/vidore_v3_finance_en#license-information) · [ViDoRe V3 paper](https://arxiv.org/abs/2601.08620) · [Upstream ViDoRe benchmark code](https://github.com/illuin-tech/vidore-benchmark)

## LegalBench-RAG mini

The OAM document retrieval evaluation uses all 776 mini queries over 714 plain-text contracts and policies from ContractNLI, CUAD, MAUD, and PrivacyQA. It assigns neutral document IDs and scores character overlap with annotated evidence in the top five hits using the pinned Agent Memory Benchmark (AMB) implementation. [Benchmark paper](https://arxiv.org/abs/2408.10343) · [Pinned AMB implementation](https://github.com/vectorize-io/agent-memory-benchmark/blob/01bd83f3fa5245d6be3986cfab81fdd828f26acd/src/memory_bench/dataset/knowledge.py) · [OAM aggregate results](eval_results/legalbench-ragmini-20261125/README.md)

Download the authors' prepared corpus and annotations and place the `corpus/` and `benchmarks/` directories under `datasets/legalbench-rag/`. The frozen question selection and per-document SHA-256 records are retained with the original run. The public OAMB entry provides aggregate results and upstream provenance. Its pinned Hindsight comparison archive has SHA-256 `2b91e1bfe6910901157899428dc923d03fb6265ebdc7bb2cc081e1b19dcea65c`. [Upstream dataset download](https://github.com/zeroentropy-ai/legalbenchrag#download) · [Pinned Hindsight archive](https://raw.githubusercontent.com/vectorize-io/agent-memory-benchmark/01bd83f3fa5245d6be3986cfab81fdd828f26acd/outputs/legalbench-rag/hindsight-no-filenames/retrieval/mini.json.gz)

The upstream benchmark repository uses the MIT license and directs users to the usage policies of the four source datasets. Keep the downloaded corpus and annotations outside Git. OAMB publishes aggregate measurements for this run. [Upstream license](https://github.com/zeroentropy-ai/legalbenchrag/blob/master/LICENSE) · [Source dataset usage policies](https://github.com/zeroentropy-ai/legalbenchrag#usage)
