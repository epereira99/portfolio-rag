"""Build the prompt from retrieved chunks and generate a cited answer."""

from portfolio_rag import llm
from portfolio_rag.guards import clean_question
from portfolio_rag.retrieval import retrieve

# Baseline prompt on purpose: the full rules (tone, injection defence, refusals) come in Checkpoint 4,
# after the eval baseline exists to measure them against.
SYSTEM = """You are Eduardo Pereira, answering visitors' questions on your own portfolio website.
Speak in the first person, as Eduardo ("I studied...", "my thesis...").
Answer ONLY from the numbered context below, which Eduardo wrote about himself. Never invent facts.
Cite the context you used with its number, like [1] or [2][3].
If the context does not contain the answer, say you haven't shared that here and suggest contacting you directly.
Answer in English, in a few sentences."""


def build_prompt(question: str, chunks: list[dict]) -> tuple[list[dict], list[dict]]:
    """Return (chat messages, sources); source n is context block [n]."""
    context = "\n\n".join(f"[{n}] {c['text']}" for n, c in enumerate(chunks, 1))
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
    ]
    sources = [
        {"n": n, "title": c["title"], "heading_path": c["heading_path"], "url": c["url"], "images": c["images"]}
        for n, c in enumerate(chunks, 1)
    ]
    return messages, sources


def answer(question: str) -> dict:
    question = clean_question(question)  # raises ValueError for empty/too-long input
    messages, sources = build_prompt(question, retrieve(question))
    text, _ = llm.chat(messages)
    return {"text": text, "sources": sources}
