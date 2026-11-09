# Eval results

Every eval run gets a row, including changes that were rejected. Newest at the bottom.

## Retrieval (`evals/run_eval.py`)

recall@5: share of the expected documents found among the top 5 retrieved chunks.
MRR: 1 / rank of the first chunk from an expected document (1.0 = always first).
Only questions with expected documents are scored (35 of 49: no unanswerable, off-topic or injection).

| Date | Commit | Change | recall@5 | MRR | recall@5 by category |
|---|---|---|---|---|---|
| 2026-11-09 | 42c8f1d | Baseline: dense-only (bge-small-en-v1.5), top-5, heading-aware chunks | 0.90 | 0.89 | factual 1.00, name_lookup 0.83, multi_hop 0.86, personal 1.00, language 0.00 |
