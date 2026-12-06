# Third-Party Components

This inventory covers direct dependencies and embedded third-party materials. The `uv.lock` file records exact versions and transitive dependencies.

| Component | Role | License | Distribution |
|---|---|---|---|
| Pydantic | Strict immutable runtime contracts and versioned artifact parsing | MIT | Runtime dependency |
| PyYAML | Benchmark configuration loading | MIT | Runtime dependency |
| Typer | CLI composition | MIT | Runtime dependency |
| HTTPX | Original REST adapters and OpenAI-compatible model transport | BSD-3-Clause | Runtime dependency |
| tiktoken | Protocol-frozen ordinary-text token counting and chunking | MIT | Runtime dependency |
| Apache Arrow | Schema-preserving reads of pinned Parquet workload inputs | Apache-2.0 | Runtime dependency |
| pytest | Unit and contract test runner | MIT | Development dependency |
| Hypothesis | Canonical identity and state property tests | MPL-2.0 | Development dependency |
| Ruff | Formatting and static linting | MIT | Development dependency |
| mypy | Static type checking | MIT | Development dependency |
| pytest-asyncio | Async model-transport tests | Apache-2.0 | Development dependency |
| huggingface_hub | Pinned benchmark dataset downloads | Apache-2.0 | Download dependency |
| HTTPX with SOCKS support | Hub transport through configured proxies | BSD-3-Clause | Download dependency |
| pypdfium2 | PDF page import for ViDoRe corpus preparation | BSD-3-Clause, Apache-2.0 and bundled dependency notices | Download dependency |
| Mem0 | Optional Python SDK comparison profile | Apache-2.0 | Optional `mem0-sdk` dependency |
| LongMemEval prompt excerpts | Attributed judge PromptPack templates | MIT | Embedded runtime PromptPack data |
| Mem0-origin BEAM prompt excerpts | Recorded AMB answer and nugget-judge variants | Apache-2.0 upstream; [provenance](prompt-packs/README.md#native-oam-campaign-prompts) | Embedded native OAM prompt templates and [license](prompt-packs/LICENSE.Mem0) |
| Mem0 extraction parser excerpts | Regression fixture for pinned native ingestion | Apache-2.0 | Test-only excerpt and [license](provider-services/tests/fixtures/LICENSE.Mem0) |
| OAM private-evaluator helpers | Reasoning request adaptation and offline context-noise accounting/tests | MIT, copyright 2026 Rocke Dong | Adapted into native evaluation; [retained license](src/oamb/workloads/LICENSE.OAM-eval) |

The packaged AMB historical view contains only factual identifiers,
categories, verdicts, measurements, aggregates, and immutable producer/source
provenance. That historical evidence pack distributes no AMB code, prompt, question, answer, context,
reasoning, raw response, UI, or documentation expression, and does not relicense
the producer artifact. The external evidence record pins its producer
repository/revisions, source path/hash/byte count, attestation hash/revision,
transformation allowlist, and derived pack hash.

Provider images, source archives, datasets, PromptPacks, and imported evidence
retain their own upstream licenses and notices. Their inclusion in a local
workflow does not relicense them under Apache-2.0.

The complete notices for distributed prompt excerpts are installed from
`prompt-packs/`. Prompt manifests bind the exact upstream revision, source-file
SHA-256, extracted-template SHA-256, and OAMB-rendered template SHA-256.

The archived LME-500 and LME-60 question and context evidence retains the [LongMemEval MIT notice](https://github.com/rocke2020/open-agent-memory-benchmark/blob/a418bc9038165e2a9f5e48a8cb66f5b5109bf6a7/eval_results/lme500/LICENSES/LongMemEval-MIT.txt). The archived BEAM-10M question and context evidence and derived per-question results retain the [BEAM attribution and CC BY-SA 4.0 terms](https://github.com/rocke2020/open-agent-memory-benchmark/blob/a418bc9038165e2a9f5e48a8cb66f5b5109bf6a7/eval_results/beam10m/LICENSES/BEAM-CC-BY-SA-4.0.md). Each archive retains its own prompt notices.

The archived November 17 LME-500 projection retains the LongMemEval MIT notice alongside OAM contexts, visible model outputs and factual call metadata. It records request-message and source hashes for AMB revision `7021c59c3497d1dd08d61f12fa4629be983fcfb1`, which has no explicit repository license. [Archived projection and notices](https://github.com/rocke2020/open-agent-memory-benchmark/blob/a418bc9038165e2a9f5e48a8cb66f5b5109bf6a7/eval_results/lme500-20261117/README.md)
