# LegalBench-RAG mini — November 25, 2026 (UTC)

## Overview

OAM reached **88.45% character Recall@5** on all **776 questions** over **714 documents**, compared with **87.22%** in Hindsight's published run. The evaluation measured retrieval of annotated evidence, with model reranking and zero answer or judge calls.

## 1. Results

Both runs used the same original questions and plain-text contracts and policies with neutral document identifiers. Agent Memory Benchmark (AMB) maps the returned text from up to five hits back to the source documents. Character Recall@5 is the share of annotated evidence characters recovered, averaged equally across questions. Character Precision@5 is the share of located retrieved characters that overlap the annotations, also averaged across questions. [Pinned AMB scorer](https://github.com/vectorize-io/agent-memory-benchmark/blob/01bd83f3fa5245d6be3986cfab81fdd828f26acd/src/memory_bench/dataset/knowledge.py) · [Published Hindsight retrieval results](https://raw.githubusercontent.com/vectorize-io/agent-memory-benchmark/01bd83f3fa5245d6be3986cfab81fdd828f26acd/outputs/legalbench-rag/hindsight-no-filenames/retrieval/mini.json.gz)

| Metric | OAM Normal, tuned | Hindsight, published |
| --- | ---: | ---: |
| Character Recall@5 | **88.45%** | 87.22% |
| Character Precision@5 | **4.05%** | 3.83% |
| Questions with zero recall | 72 | 84 |
| Mean AMB-formatted retrieval context | 3,702 tokens | 3,821 tokens |
| Retrieval p50 | 3.388 s | 3.251 s |
| Retrieval p95 | 5.693 s | 7.984 s |

The context row counts the complete AMB-formatted retrieval output. OAM's complete native context, including citations, averaged **3,993 tokens** and peaked at the **4,096-token cap**. The native and AMB-formatted counts represent different renderings.

OAM latency is from its isolated evaluation with local CPU embeddings, a remote DeepSeek Flash reranker, and four concurrent recall clients. The timings include reranker fallback time within requests. Hindsight latency comes from the published run in its own environment. These are descriptive measurements from separate environments.

## 2. OAM settings

The tuned run used Normal retrieval with document guidance (`search.resource_document_guidance: true`) and a fresh index built with source-opening embeddings (`resource.plain_text_embedding_opening: true`). This embedding recipe prepended the first 40 words of each document to the passage before embedding with BAAI BGE Small English v1.5, using a 512-WordPiece input limit. The query embedding used the full original question. The index used a chunk target of 384 estimated tokens and a cap of 512, with abstract generation disabled.

Recall used per-term lexical ranking, reciprocal rank fusion with an offset of 20, and up to 144 fused candidates and 144 reranker candidates. DeepSeek Flash reranked the candidates with reasoning disabled. OAM could include contiguous neighboring passages from the same source in each returned excerpt, subject to the overall context budget. The benchmark evaluated at most five returned hits per question.

A second full OAM run with passage-body embeddings reached 86.41% Recall@5. The opening-embedding run had higher aggregate recall while PrivacyQA recall fell from 95.48% to 93.55%. Hindsight scored higher on PrivacyQA and CUAD.

## 3. Evidence scope

An independent scorer replay reproduced all 776 per-question scores from the native responses, and a separate check verified source text and locators for 3,088 returned hits. OAM's per-question responses, traces, and exact runtime bundle are outside this report. [Evaluation results index](../README.md)

[Recorded run configuration](run-config.json) · [776 per-question metrics](scores.csv). The CSV preserves full-precision recall and saved AMB context counts; precision is rounded per question in the source artifact. Average the recall column to recompute the full-set score and count its zeros to reproduce the zero-recall total. Source matching and retrieval replay require the native responses, source text, traces and runtime bundle. The archived OAM HEAD identifies the checkout observed during the run. Equivalence to a clean build remains unverified.
