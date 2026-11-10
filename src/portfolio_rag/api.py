"""HTTP API. POST /chat streams an answer as speech-bubble events (Server-Sent Events); GET /health.

Run locally: uv run uvicorn portfolio_rag.api:app --reload --no-access-log
"""

import json
import logging
import re
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field

from portfolio_rag import retrieval
from portfolio_rag.config import settings
from portfolio_rag.generation import CONTACT, answer
from portfolio_rag.guards import MAX_CHARS, clean_question
from portfolio_rag.tracing import langfuse

log = logging.getLogger(__name__)

DAY = 24 * 3600
MAX_BODY_BYTES = 4096  # a 500-character question in JSON is far below this
LIMIT_REPLY = f"Five questions in, I think we should just talk for real! Drop me a line: {CONTACT}."
ERROR_REPLY = "Oops, my brain just lagged. Give me a moment and try again!"
CITATION = re.compile(r"\s*\[(\d+)\]")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load both embedding models before taking traffic: otherwise the first visitor after a deploy waits ~5 s.
    next(retrieval._dense().query_embed(["warm-up"]))
    next(retrieval._sparse().query_embed(["warm-up"]))
    yield
    langfuse.shutdown()  # send buffered traces before the machine stops


app = FastAPI(title="Portfolio RAG", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["GET", "POST"], allow_headers=["Content-Type"]
)

# shortcut: counts live in memory, so they reset on restart and aren't shared between machines;
# fine for a single Fly machine, move to Redis if we ever scale out. IPs are never written anywhere.
_asked: dict[str, deque] = defaultdict(deque)


class ChatRequest(BaseModel):
    question: str = Field(max_length=MAX_CHARS)
    session_id: str | None = Field(default=None, max_length=64)  # random per page visit, no cookies


@app.middleware("http")
async def limit_body_size(request: Request, call_next):
    # shortcut: relies on Content-Length; a chunked body without it is still capped by the question's max_length
    if int(request.headers.get("content-length") or 0) > MAX_BODY_BYTES:
        return JSONResponse({"detail": "Request too large"}, status_code=413)
    return await call_next(request)


def client_ip(request: Request) -> str:
    # Fly's proxy sets Fly-Client-IP to the visitor's real address; request.client is the proxy itself.
    return request.headers.get("fly-client-ip") or (request.client.host if request.client else "unknown")


def take_question(ip: str, now: float) -> bool:
    """Record a question for this IP; False if it already used its daily allowance."""
    asked = _asked[ip]
    while asked and now - asked[0] > DAY:
        asked.popleft()
    if len(asked) >= settings.questions_per_day:
        return False
    asked.append(now)
    return True


def to_events(text: str, sources: list[dict]) -> list[tuple[str, object]]:
    """Answer text -> one bubble per sentence (citations stripped), then read-more links and images of cited sources."""
    cited = {int(n) for n in CITATION.findall(text)}
    bubbles: list[str] = []
    for s in (CITATION.sub("", s).strip() for s in SENTENCE_END.split(text.strip())):
        if not s:
            continue  # e.g. a citation marker left alone after the last sentence
        if bubbles and not re.search(r"\w", s):  # an emoji or stray punctuation joins the previous bubble
            bubbles[-1] += f" {s}"
        else:
            bubbles.append(s)
    used = [s for s in sources if s["n"] in cited]
    links, images, seen = [], [], set()
    for s in used:
        if s["url"] != "/" and s["url"] not in seen:  # "/" means no project dialog to open
            seen.add(s["url"])
            links.append({"title": s["title"], "url": s["url"]})
        for img in s["images"]:
            if img["src"] not in seen:
                seen.add(img["src"])
                images.append(img)
    return [*(("bubble", {"text": b}) for b in bubbles), ("links", links), ("images", images), ("done", {})]


def sse(event: str, data: object) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/chat")
def chat(body: ChatRequest, request: Request) -> StreamingResponse:
    try:
        question = clean_question(body.question)
    except ValueError as e:  # invalid input doesn't use up the visitor's questions
        raise HTTPException(status_code=400, detail=str(e))

    ip, now = client_ip(request), time.time()
    if not take_question(ip, now):
        events = to_events(LIMIT_REPLY, [])
    else:
        try:
            result = answer(question, session_id=body.session_id)
            events = to_events(result["text"], result["sources"])
        except Exception:
            log.exception("answer failed")
            _asked[ip].pop()  # our failure: give the question back
            events = to_events(ERROR_REPLY, [])
    return StreamingResponse((sse(e, d) for e, d in events), media_type="text/event-stream")
