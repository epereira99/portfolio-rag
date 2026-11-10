"""Find the chunks most relevant to a question: dense, or hybrid (dense + BM25 fused with RRF)."""

import re
from functools import cache

from fastembed import SparseTextEmbedding, TextEmbedding
from qdrant_client import QdrantClient, models

from portfolio_rag.config import settings
from portfolio_rag.ingest import DENSE, SPARSE

CANDIDATES = 20  # each search proposes this many chunks before fusion picks the top k
# The corpus is all about Eduardo and written in the first person, so his name is rare in it (mostly photo alt text):
# BM25 rated it the most informative word in every "What did Eduardo..." question. It carries no information here.
SUBJECT = re.compile(r"\b(Eduardo|Pereira)('s)?\b", re.IGNORECASE)


@cache
def _dense() -> TextEmbedding:
    return TextEmbedding(settings.embedding_model)  # load each model once per process


@cache
def _sparse() -> SparseTextEmbedding:
    return SparseTextEmbedding(settings.sparse_model)


@cache
def _client() -> QdrantClient:
    return QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)


def cap_per_doc(hits: list, k: int, cap: int) -> list:
    """Best k hits with at most `cap` from any one document, so one long file can't fill every slot."""
    picked, per_doc = [], {}
    for h in hits:
        doc = h.payload["doc_id"]
        if per_doc.get(doc, 0) < cap:
            picked.append(h)
            per_doc[doc] = per_doc.get(doc, 0) + 1
        if len(picked) == k:
            break
    return picked


def retrieve(question: str, k: int = settings.top_k, mode: str | None = None) -> list[dict]:
    """Return the top-k chunk payloads, each with its score (similarity for dense, RRF score for hybrid)."""
    mode = mode or settings.retrieval_mode
    # query_embed (not passage_embed): bge models embed questions with a search instruction prefix
    dense = next(_dense().query_embed([question])).tolist()
    if mode == "dense":
        hits = _client().query_points(settings.collection, query=dense, using=DENSE, limit=k).points
    elif mode == "hybrid":
        s = next(_sparse().query_embed([SUBJECT.sub(" ", question)]))
        hits = _client().query_points(
            settings.collection,
            prefetch=[
                models.Prefetch(query=dense, using=DENSE, limit=CANDIDATES),
                models.Prefetch(
                    query=models.SparseVector(indices=s.indices.tolist(), values=s.values.tolist()),
                    using=SPARSE,
                    limit=CANDIDATES,
                ),
            ],
            # RRF ranks by position in each list, so the two searches' incomparable scores never get mixed
            query=models.FusionQuery(fusion=models.Fusion.RRF),
            limit=CANDIDATES if settings.max_per_doc else k,
        ).points
        if settings.max_per_doc:
            hits = cap_per_doc(hits, k, settings.max_per_doc)
    else:
        raise ValueError(f"unknown retrieval_mode {mode!r}")
    return [{**h.payload, "score": h.score} for h in hits]


if __name__ == "__main__":
    import sys

    for hit in retrieve(" ".join(sys.argv[1:])):
        print(f"{hit['score']:.3f}  {hit['heading_path']}")
