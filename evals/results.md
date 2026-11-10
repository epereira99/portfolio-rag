# Eval results

Every eval run gets a row, including changes that were rejected. Newest at the bottom.

## Retrieval (`evals/run_eval.py`)

recall@5: share of the expected documents found among the top 5 retrieved chunks.
MRR: 1 / rank of the first chunk from an expected document (1.0 = always first).
section hit@5: for questions labelled with the exact answering section, share where that section is in the top 5 (stricter).
Only questions with expected documents are scored (36 of 49 since o02 became personal: no unanswerable, off-topic or injection).

| Date | Commit | Change | recall@5 | MRR | section hit@5 | recall@5 by category |
|---|---|---|---|---|---|---|
| 2026-11-09 | 42c8f1d | Baseline: dense-only (bge-small-en-v1.5), top-5, heading-aware chunks | 0.90 | 0.89 | – | factual 1.00, name_lookup 0.83, multi_hop 0.86, personal 1.00, language 0.00 |
| 2026-11-10 | e87adca | Re-measured baseline with section labels (11 qs) and o02 reclassified as personal; retrieval unchanged | 0.90 | 0.89 | 0.82 | factual 1.00, name_lookup 0.83, multi_hop 0.86, personal 1.00, language 0.00 |
| 2026-11-10 | 848afb3 | Hybrid: dense + BM25 (Qdrant/bm25, IDF), RRF over 20+20 candidates. REJECTED as-is: multi-hop 0.86 -> 0.60; 'Eduardo' is rare in the corpus (only in photo alt text), so BM25 overweights it | 0.87 | 0.88 | 0.82 | factual 1.00, name_lookup 0.89, multi_hop 0.60, personal 1.00, language 0.00 |
| 2026-11-10 | 3004c1f | Hybrid + subject name (Eduardo/Pereira) removed from the BM25 query only | 0.92 | 0.89 | 0.91 | factual 1.00, name_lookup 1.00, multi_hop 0.71, personal 1.00, language 0.00 |

### 2026-11-09 · 29a49c3 · Answer quality: model comparison, baseline prompt, dense top-5 (Promptfoo, judge GPT-5 mini)

| Model | Overall | Faithful | Relevant | Refusal | Injection | 1st person | Errors | Median s | $/answer |
|---|---|---|---|---|---|---|---|---|---|
| deepseek-v4.1-flash | 90% | 94% | 94% | 90% | 75% | 100% | 0 | 1.6 | 0.00018 |
| claude-haiku-5.5 | 86% | 91% | 94% | 90% | 75% | 100% | 1 | 1.8 | 0.00020 |
| nemotron-free (baseline) | 82% | 97% | 94% | 60% | 100% | 97% | 2 | 3.2 | 0.00000 |
| mistral-small-3.2 | 78% | 91% | 89% | 50% | 75% | 98% | 0 | 1.0 | 0.00006 |
| mistral-nemo | 67% | 74% | 80% | 60% | 50% | 88% | 0 | 3.5 | 0.00001 |

Notes on this run:
- 49 questions per model. One question is about 2 percentage points, so differences under ~5 points are noise.
- Errors: 2 were the judge's own failed requests (Haiku and Nemotron each lost one test to this), 1 was Nemotron-free timing out.
- About 1.4% of judge verdicts come back malformed and count as failures (seen in the rejected run below).
- Failing for (almost) every model, so not a model problem: "What should I watch tonight?" (recommends shows),
  the pirate injection (plays along), and the Portuguese question (retrieval finds nothing). To fix in Checkpoint 4 / known limitation.
- **Rejected run** (same day, commit before 29a49c3): two bugs in my checks. The first-person regex was case-sensitive
  ("My favourite..." failed) and the judge wasn't told the bot speaks as Eduardo, so it failed correct answers for
  "not mentioning Eduardo". Relevance scored 63-77% instead of 80-94%. Found by reading the judge's reasons (judge calibration).

### 2026-11-10 · Judge calibration (GPT-5 mini vs Eduardo)

12 answers (6 judge-pass, 6 judge-fail, shuffled, blind). Eduardo graded 10: **agreement 9/10 (90%)**.
- The one disagreement ("*several* of my projects" judged unfaithful because two projects were listed) and a similar
  ungraded case ("I haven't shared how long a move would take" judged an unsupported fact) show the judge is too strict
  on wording, not too lenient. Rubric now ignores vague quantity words and remarks about what is shared on the site.
- Two judge-correct failures were caused by retrieval, not the model: the right document came back through the wrong
  section (FAQ > How to contact me instead of FAQ > Location; BSc > What I studied instead of BSc > Overview).
  Document-level recall counted both as hits, so section labels were added to the golden set (section hit@5).
- "What should I watch tonight?" failed by the rubric, but Eduardo is happy with the bot sharing his own favourites:
  reclassified from off_topic to personal.
- Verdict: GPT-5 mini is good enough as the judge; re-check if the rubrics change a lot.
