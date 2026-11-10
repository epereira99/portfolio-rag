from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All settings come from env vars or .env, so keys never live in code."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    corpus_dir: Path = Path("corpus")
    qdrant_url: str = "http://localhost:6333"
    collection: str = "profile"
    embedding_model: str = "BAAI/bge-small-en-v1.5"  # small English model, runs locally via fastembed
    sparse_model: str = "Qdrant/bm25"  # keyword (BM25) vectors; Qdrant applies the IDF weighting
    retrieval_mode: str = "hybrid"  # "hybrid" (dense + BM25, RRF fusion) or "dense"; kept switchable for evals
    top_k: int = 5

    openrouter_api_key: str = ""
    # Dev default after the Checkpoint 2 comparison (tied with claude-haiku-5.5; re-decide after Checkpoint 4)
    llm_model: str = "deepseek/deepseek-v4.1-flash"


settings = Settings()
