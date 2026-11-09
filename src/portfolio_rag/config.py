from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All settings come from env vars or .env, so keys never live in code."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    corpus_dir: Path = Path("corpus")
    qdrant_url: str = "http://localhost:6333"
    collection: str = "profile"
    embedding_model: str = "BAAI/bge-small-en-v1.5"  # small English model, runs locally via fastembed
    top_k: int = 5

    openrouter_api_key: str = ""
    llm_model: str = "nvidia/nemotron-3.5-super-vl:free"  # Checkpoint 1 baseline; the eval picks the final model in Checkpoint 2


settings = Settings()
