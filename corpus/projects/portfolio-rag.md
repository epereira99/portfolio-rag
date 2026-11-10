---
type: project
title: Ask-me-anything RAG assistant
url: /?project=portfolio-rag
date: 2026-11-10
---

# Ask-me-anything RAG assistant

## Summary
My ask-me-anything RAG assistant is a personal project I built in my own time in November 2026: the assistant at the campfire on my portfolio website, which answers visitors' questions about me in my own voice. It scored 93–97% on a 60-question test set, and answers take about 1.2 seconds.

Tech: Python, FastAPI, Qdrant, Claude API, Promptfoo, Langfuse, Fly.io.

## Problem
It is more fun and interactive to ask me questions than to read a huge text about me, and on an AI Engineer's website it only makes sense to have such a feature. A large system prompt about me and my story might have been enough, but I built my ask-me-anything assistant as a retrieval-augmented generation (RAG) system, both to make sure the answers are accurate and faithful to my story and to get experience building a more advanced system.

## Approach & tech
### Retrieval and answers
My RAG assistant is a FastAPI service over a knowledge base I wrote myself about my education, projects and interests. Retrieval is hybrid: dense embeddings and BM25 in Qdrant, fused with reciprocal rank fusion. Claude Haiku answers in the first person with citations, which become read-more links and photos on my website. Guardrails handle off-topic questions, prompt injection and non-English questions, every step is traced in Langfuse, and it runs in Docker on Fly.io.

### Measured decisions
In my RAG assistant, every piece of complexity had to move an eval number or fix an observed failure. Removing my name from the keyword query and keeping at most two chunks per document took recall@5 from 0.90 to 0.95. A reranker was not added, because recall was already above the 0.90 gate I set. The model was picked from five candidates with Promptfoo and an LLM judge that I calibrated against my own grading (90% agreement).

## Results
My RAG assistant scored 93–97% across two identical runs of a 60-question test set (faithfulness 97–100%), the gap being the set's run-to-run noise. Answers take about 1.2 seconds and cost about $0.17 per 1,000 questions.

## What went wrong / lessons
Building my RAG assistant, naive hybrid search first made retrieval worse: multi-hop recall dropped from 0.86 to 0.60, because my name is rare in a first-person knowledge base, so BM25 overweighted it. And my first answer-quality run was wrong because of bugs in my own checks (a case-sensitive first-person check, and a judge that didn't know the bot speaks as me); I found them by reading the judge's reasons.
