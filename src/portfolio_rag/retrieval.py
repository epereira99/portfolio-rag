"""Find the chunks most relevant to a question (dense-only baseline)."""

from functools import cache

from fastembed import TextEmbedding
from qdrant_client import QdrantClient

from portfolio_rag.config import settings
from portfolio_rag.ingest import DENSE


@cache
def _embedder() -> TextEmbedding:
    return TextEmbedding(settings.embedding_model)  # load the model once per process


@cache
def _client() -> QdrantClient:
    return QdrantClient(url=settings.qdrant_url)


def retrieve(question: str, k: int = settings.top_k) -> list[dict]:
    """Return the top-k chunk payloads, each with its similarity score."""
    # query_embed (not passage_embed): bge models embed questions with a search instruction prefix
    vector = next(_embedder().query_embed([question])).tolist()
    hits = _client().query_points(settings.collection, query=vector, using=DENSE, limit=k).points
    return [{**h.payload, "score": h.score} for h in hits]


if __name__ == "__main__":
    import sys

    for hit in retrieve(" ".join(sys.argv[1:])):
        print(f"{hit['score']:.3f}  {hit['heading_path']}")
