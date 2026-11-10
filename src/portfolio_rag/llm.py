"""Thin provider-agnostic LLM wrapper: any OpenAI-compatible chat endpoint (OpenRouter today)."""

import httpx

from portfolio_rag.config import settings

URL = "https://openrouter.ai/api/v1/chat/completions"


class EmptyAnswer(RuntimeError):
    """The model returned no text, e.g. blocked by the provider's content filter."""


def chat(messages: list[dict], max_tokens: int = 1000, model: str | None = None) -> tuple[str, dict]:
    """Return (answer text, usage incl. tokens and cost in USD). max_tokens leaves room for reasoning models."""
    if not settings.openrouter_api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not set (see .env.example)")
    model = model or settings.llm_model
    response = httpx.post(
        URL,
        headers={"Authorization": f"Bearer {settings.openrouter_api_key}"},
        json={"model": model, "messages": messages, "max_tokens": max_tokens, "usage": {"include": True}},
        timeout=60,
    )
    response.raise_for_status()
    body = response.json()
    choice = body["choices"][0]
    if not choice["message"].get("content"):
        raise EmptyAnswer(f"{model} returned no answer (finish_reason={choice.get('finish_reason')})")
    return choice["message"]["content"], body.get("usage", {})
