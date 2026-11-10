"""Embed the corpus and sync it into Qdrant. Run: uv run python -m portfolio_rag.ingest"""

from dataclasses import asdict

from fastembed import SparseTextEmbedding, TextEmbedding
from qdrant_client import QdrantClient, models

from portfolio_rag.chunking import load_corpus
from portfolio_rag.config import settings

DENSE = "dense"  # meaning-based vector
SPARSE = "bm25"  # keyword vector: which words occur, weighted by how rare they are (IDF, computed by Qdrant)


def ingest() -> None:
    chunks = load_corpus(settings.corpus_dir)
    texts = [c.text for c in chunks]
    dense = list(TextEmbedding(settings.embedding_model).passage_embed(texts))
    sparse = list(SparseTextEmbedding(settings.sparse_model).passage_embed(texts))

    client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)
    if client.collection_exists(settings.collection):
        # One-time migration: collections created before Checkpoint 3 have no BM25 vector.
        if SPARSE not in (client.get_collection(settings.collection).config.params.sparse_vectors or {}):
            client.delete_collection(settings.collection)
    if not client.collection_exists(settings.collection):
        client.create_collection(
            settings.collection,
            vectors_config={DENSE: models.VectorParams(size=len(dense[0]), distance=models.Distance.COSINE)},
            sparse_vectors_config={SPARSE: models.SparseVectorParams(modifier=models.Modifier.IDF)},
        )

    client.upsert(
        settings.collection,
        points=[
            models.PointStruct(
                id=c.id,
                vector={
                    DENSE: d.tolist(),
                    SPARSE: models.SparseVector(indices=s.indices.tolist(), values=s.values.tolist()),
                },
                payload={k: x for k, x in asdict(c).items() if k != "id"},
            )
            for c, d, s in zip(chunks, dense, sparse)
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
