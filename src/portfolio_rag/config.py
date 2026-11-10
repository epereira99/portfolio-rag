from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All settings come from env vars or .env, so keys never live in code."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    corpus_dir: Path = Path("corpus")
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str | None = None  # set for Qdrant Cloud; local Docker needs none
    collection: str = "profile"
    embedding_model: str = "BAAI/bge-small-en-v1.5"  # small English model, runs locally via fastembed
    sparse_model: str = "Qdrant/bm25"  # keyword (BM25) vectors; Qdrant applies the IDF weighting
    retrieval_mode: str = "hybrid"  # "hybrid" (dense + BM25, RRF fusion) or "dense"; kept switchable for evals
    top_k: int = 5
    max_per_doc: int = 2  # at most 2 chunks per document in the top k (0 = no cap); chosen by eval in Checkpoint 3

    # API (Checkpoint 5). For local widget dev: CORS_ORIGINS='["http://localhost:3000"]'
    cors_origins: list[str] = ["https://eduardo-pereira-dev.vercel.app"]
    questions_per_day: int = 5  # per visitor IP, rolling 24 h

    # Tracing (Langfuse). ENVIRONMENT keeps laptop/eval traces apart from real visitors ("production" on Fly).
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_base_url: str = "https://cloud.langfuse.com"  # EU region
    tracing_enabled: bool = True
    environment: str = "development"

    openrouter_api_key: str = ""
    # Chosen in Checkpoint 4: the only candidate meeting every target (see evals/results.md)
    llm_model: str = "anthropic/claude-haiku-5.5"


settings = Settings()
