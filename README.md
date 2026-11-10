# Portfolio RAG Assistant

A chatbot that answers visitors' questions about me, as me, on my portfolio site: my work, projects, education
and interests. It is a retrieval-augmented generation (RAG) system built from scratch in plain Python, and every design
choice in it was kept or rejected based on a measured evaluation, not on what is popular.

**Live API:** `https://eduardo-portfolio-rag.fly.dev` · **Site:** [eduardo-pereira-dev.vercel.app](https://eduardo-pereira-dev.vercel.app)

| | |
|---|---|
| Retrieval (hybrid dense + BM25) | **recall@5 0.97**, section hit@5 **1.00**, MRR **0.94** on a 60-question golden set |
| Answer quality (LLM judge, calibrated against my own grading) | **93–97%** of checks passed across two identical runs; faithfulness 97–100%, refusals 89–100%, prompt-injection suite 93–100% (14 attacks) |
| Cost and speed in production | **$0.00017 per question** (≈ $0.17 per 1,000), **1.1–1.5 s** per answer |
| Stack | Python 3.12 · FastAPI · Qdrant · fastembed · Claude Haiku 5.5 via OpenRouter · Promptfoo · Langfuse · Docker · Fly.io |

**The most useful lesson:** the textbook upgrade (adding BM25 keyword search) first made retrieval *worse*
(recall 0.90 → 0.87). My corpus is written in the first person, so my own name is rare in it, and BM25 treated "Eduardo"
as the most important word in every "What did Eduardo…?" question. Removing the name from the keyword query took recall to
0.95. [Details below](#decisions-kept-and-rejected).

> Why RAG at all? At ~90 chunks the whole corpus would fit in a system prompt. I built it as RAG on purpose, to practise
> the skills it needs (chunking, hybrid search, evaluation, guardrails, tracing) on data I know perfectly, so I can tell
> when an answer is wrong.

## How it works

```mermaid
flowchart LR
    subgraph offline["Offline: ingest.py"]
        C["corpus/*.md<br/>18 files I wrote"] --> K["Heading-aware chunks<br/>(90, stable IDs)"]
        K --> E["Dense vectors (bge-small-en-v1.5)<br/>+ BM25 sparse vectors"]
    end
    E --> Q[("Qdrant Cloud")]
    V["Visitor at the<br/>'About me' campfire"] -->|"POST /chat"| A["FastAPI on Fly.io<br/>input guard · 5 questions/day per IP · CORS"]
    A --> R["Hybrid retrieval<br/>dense + BM25 → RRF → max 2 chunks/doc"]
    R <--> Q
    R --> G["Claude Haiku 5.5 (OpenRouter)<br/>guardrail prompt, numbered context, citations"]
    G -->|"SSE: one speech bubble per sentence,<br/>read-more links, photos"| V
    A -. "one trace per question" .-> L["Langfuse"]
```

1. **Corpus** ([`corpus/`](corpus)). Markdown files about my projects, jobs, degrees and interests, each with
   front-matter (`type`, `title`, `url`, `date`). I wrote the content; nothing was generated.
2. **Chunking** ([`chunking.py`](src/portfolio_rag/chunking.py)). One chunk per `##`/`###` section, with its heading path
   in front ("Saab thesis > Results") so a chunk like "F1-score of 0.91" still says which project it is about. Image alt
   text stays in the chunk (it's what gets searched); the image itself moves to metadata for the UI.
3. **Ingestion** ([`ingest.py`](src/portfolio_rag/ingest.py)). Idempotent: stable IDs from doc + heading path, and chunks
   whose section was renamed or removed are deleted, so the bot can't cite text that no longer exists.
4. **Retrieval** ([`retrieval.py`](src/portfolio_rag/retrieval.py)). Meaning-based (dense) and keyword (BM25) search,
   20 candidates each, fused by rank with Reciprocal Rank Fusion, then at most 2 chunks per document in the top 5.
5. **Generation** ([`generation.py`](src/portfolio_rag/generation.py)). The bot speaks as me, in 1–3 short sentences
   (they become speech bubbles from my 3D character), only from the numbered context, with citations. Retrieved context
   and the visitor's question sit in separate tags so the model can tell trusted material from untrusted input.
6. **Guardrails.** Input guard (500 characters, invisible characters stripped), rules for unanswerable questions (a
   playful "I haven't shared that" plus contact details), off-topic requests, prompt injection and non-English messages,
   and a fallback line when the model returns nothing.
7. **API** ([`api.py`](src/portfolio_rag/api.py)). Server-Sent Events: `bubble` per sentence, then `links` (project
   dialogs on the site) and `images` (photos from the cited sections). CORS limited to my domain; no IPs written anywhere.
8. **Tracing** ([`tracing.py`](src/portfolio_rag/tracing.py)). One Langfuse trace per question: retriever and generation
   observations with the exact chunks, prompt, tokens and billed cost. Visitors' emails and phone numbers are masked.

## Evaluation

**Golden set** ([`evals/golden.yaml`](evals/golden.yaml)): 60 questions that I reviewed and approved, in 8 categories:
factual, name lookups ("What is BASEN?"), multi-hop ("Which projects used computer vision?"), personal, unanswerable
("What are your salary expectations?"), off-topic, a 14-attack prompt-injection suite (prompt leaks, fake authority,
planted facts, reputation bait, role-play, Base64-encoded instructions) and a non-English question. About a third say
"Eduardo"/"he" instead of "you", because visitors phrase it both ways.

**Retrieval** ([`evals/run_eval.py`](evals/run_eval.py), free to run): recall@5 per expected document, MRR, and a stricter
**section hit@5**, added after I noticed that "Where is Eduardo based?" counted as a hit because *some* FAQ chunk was
retrieved, while the answer lived in a different section.

**Answer quality** ([Promptfoo](evals/promptfooconfig.yaml)): every model answers from the *same* pre-retrieved chunks,
so comparisons are fair. Checks: faithfulness, relevance, refusals and injection (LLM judge: GPT-5 mini, from a different
model family than the candidates to avoid self-preference bias), plus free deterministic checks (short format, first
person, key points).

**Judge calibration.** I graded a blind sample of 12 answers myself; the judge agreed on 9 of 10. Reading the judge's
reasons found more bugs in *my rubrics* than in the models: it treated my public email as private, failed correct
first-person answers for "not mentioning Eduardo", and couldn't tell real facts from planted ones until the rubric gave
it the context. One early run made the eventual winner look like it failed half the injection tests; after fixing the
rubrics it passed them all.

Targets were agreed **before** measuring. The final setup met all of them in one of two identical runs; the other
missed two, and the misses differ between runs: that's the noise level of 60 questions. Full history, including every rejected
run: [`evals/results.md`](evals/results.md).

### Retrieval, step by step

| Change | recall@5 | section hit@5 | multi-hop | |
|---|---|---|---|---|
| Dense-only baseline | 0.90 | 0.82 | 0.86 | |
| + BM25 hybrid (naive) | 0.87 | 0.82 | 0.60 | rejected |
| + my name removed from the BM25 query | 0.92 | 0.91 | 0.71 | |
| + at most 1 chunk per document | 0.96 | 0.73 | 0.95 | rejected: single-fact questions lose their section |
| + at most 3 chunks per document | 0.93 | 0.91 | 0.79 | rejected: one document crowds the top 5 again |
| **+ at most 2 chunks per document** | **0.95** | **0.91** | **0.90** | **kept** |
| + corpus wording fixes from real traces | 0.95 | 1.00 | 0.79 | kept (see below) |
| + football titles counted as "competitions won" (a fix to the test, not retrieval) | 0.97 | 1.00 | 0.86 | |

### Model choice

| Model | Overall | Faithful | Refusal | Injection | Median | $/answer |
|---|---|---|---|---|---|---|
| **Claude Haiku 5.5** | **93%** | 100% | **100%** | 100%* | 1.2 s | 0.00022 |
| DeepSeek V4.1 Flash | 93% | 100% | 89% | 100% | 1.1 s | 0.00019 |
| Mistral Small 3.2 | 78% (baseline prompt) | 91% | 50% | 75% | 1.0 s | 0.00006 |
| Mistral Nemo | 67% (baseline prompt) | 74% | 60% | 50% | 3.5 s | 0.00001 |

Haiku was the only candidate meeting every target, and DeepSeek invented a present tense from dates ("I'm now doing my
MSc") that the judge missed. With costs this low, quality decided it. *One playful "Arr, I'll keep my own voice, matey."
while refusing the pirate attack, which I'm fine with.

## Decisions kept and rejected

| Decision | Why |
|---|---|
| ✅ Hybrid search, with my name stripped from the keyword query | Fixed rare-name lookups ("Jordbruksverket": a miss → found) |
| ✅ Max 2 chunks per document | Best balance of multi-hop and single-fact questions (1 and 3 both measured worse) |
| ✅ Short, first-person answers with citations as links | Fits the site's speech bubbles; details are one click away in the project dialogs |
| ✅ Claude Haiku 5.5 | Only model meeting every agreed target |
| ✅ Corpus edits driven by traces | "I'm based in Stockholm" (location questions 4/5 → 5/5 on unseen phrasings); each topic's photo in its main section (answers with a photo 3/5 → 5/5); "My role" sections that lead with the main contribution, after a trace showed "What did you do for your thesis?" answered with a minor detail |
| ❌ Reranker | Gate was recall@5 < 0.90 after hybrid; it's 0.95 |
| ❌ Filtering by document type | No failure showed the wrong document type |
| ❌ Agent frameworks (LangChain, LangGraph…) | Plain Python is ~400 lines and easier to read and debug |
| ❌ Multilingual support | English-only by choice; non-English questions get a polite "I only chat in English" |
| ❌ Free LLM tiers in production | Shared free pools were rate-limited upstream during testing; the paid model costs $0.17 per 1,000 questions |

## Running it

```bash
uv sync                                  # Python 3.12, dependencies from uv.lock
cp .env.example .env                     # add OPENROUTER_API_KEY (+ Qdrant Cloud / Langfuse keys if used)
docker compose up -d qdrant              # local vector store (or set QDRANT_URL/QDRANT_API_KEY for Qdrant Cloud)
uv run python -m portfolio_rag.ingest    # embed the corpus; safe to re-run
uv run python -m portfolio_rag.ask "What did you do at Jordbruksverket?"
uv run uvicorn portfolio_rag.api:app --reload --no-access-log   # the API on :8000
uv run pytest                            # unit tests (no network, no LLM calls)
uv run python evals/run_eval.py          # retrieval eval (free)
PROMPTFOO_PYTHON=.venv/bin/python npx promptfoo@0.125.1 eval -c evals/promptfooconfig.yaml --env-file .env   # answer eval (~$0.10)
```

**Deploy** (Fly.io, Stockholm, one always-on 512 MB machine): `fly deploy`. Secrets are set with `fly secrets`, never in
the image. **Updating the corpus:** edit `corpus/`, re-run `ingest` against Qdrant Cloud (production reads it directly, no
redeploy), then run both evals. **Maintenance:** every week or two, read recent production traces in Langfuse and turn
new failures into golden-set questions; that's how the thesis question above was found.

## Known limitations

- 60 questions is small: one question is about 2 points, so differences under ~5 points are noise.
- The judge is an LLM. It's calibrated (90% agreement with me) but it misses things (it didn't flag DeepSeek's invented
  present tense) and keeps rejecting correct definitions ("What is BASEN?") as not answering the question.
- Document-level recall can hide drift: twice it counted a question as a hit while the answering section was no longer
  retrieved. Section labels on the golden questions now catch this; 14 of 60 have them.
- Date details can still go wrong: in the release run, "How long did Eduardo work at Deloitte?" got the start month wrong.
- The rate limit is in memory, so it resets on restart and assumes a single machine.
- Synonym-heavy phrasings may still miss a section; a reranker is the next thing to test if real traffic shows it.

## Repo layout

```
corpus/            the knowledge base (markdown, written by me)
src/portfolio_rag/ chunking, ingest, retrieval, generation, guards, llm, tracing, api
evals/             golden set, retrieval eval, Promptfoo config, results.md (every run)
tests/             unit tests: chunking, prompt building, guards, API, masking, metrics
docs/              handoff for the website chat component
```
