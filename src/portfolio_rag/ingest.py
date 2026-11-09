"""Embed the corpus and sync it into Qdrant. Run: uv run python -m portfolio_rag.ingest"""

from dataclasses import asdict

from fastembed import TextEmbedding
from qdrant_client import QdrantClient, models

from portfolio_rag.chunking import load_corpus
from portfolio_rag.config import settings

DENSE = "dense"  # named vector, so a sparse BM25 vector can sit beside it in Checkpoint 3


def ingest() -> None:
    chunks = load_corpus(settings.corpus_dir)
    embedder = TextEmbedding(settings.embedding_model)
    vectors = list(embedder.passage_embed([c.text for c in chunks]))

    client = QdrantClient(url=settings.qdrant_url)
    if not client.collection_exists(settings.collection):
        client.create_collection(
            settings.collection,
            vectors_config={DENSE: models.VectorParams(size=len(vectors[0]), distance=models.Distance.COSINE)},
        )

    client.upsert(
        settings.collection,
        points=[
            models.PointStruct(id=c.id, vector={DENSE: v.tolist()}, payload={k: x for k, x in asdict(c).items() if k != "id"})
            for c, v in zip(chunks, vectors)
        ],
    )

    # Remove chunks whose section was renamed or deleted, so the bot can't cite text that no longer exists.
    current = {c.id for c in chunks}
    stored, offset = [], None
    while True:
        points, offset = client.scroll(settings.collection, limit=256, offset=offset, with_payload=False)
        stored += [str(p.id) for p in points]
        if offset is None:
            break
    stale = [i for i in stored if i not in current]
    if stale:
        client.delete(settings.collection, points_selector=models.PointIdsList(points=stale))

    total = client.count(settings.collection).count
    print(f"{len(chunks)} chunks from {len({c.doc_id for c in chunks})} docs; removed {len(stale)} stale; collection now holds {total}")


if __name__ == "__main__":
    ingest()
