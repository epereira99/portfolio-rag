# Eval results

Every eval run gets a row, including changes that were rejected. Newest at the bottom.

## Retrieval (`evals/run_eval.py`)

recall@5: share of the expected documents found among the top 5 retrieved chunks.
MRR: 1 / rank of the first chunk from an expected document (1.0 = always first).
Only questions with expected documents are scored (36 of 49: no unanswerable, off-topic or injection).

| Date | Commit | Change | recall@5 | MRR | recall@5 by category |
|---|---|---|---|---|---|
