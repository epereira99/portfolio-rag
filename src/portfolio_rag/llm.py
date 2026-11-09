"""Thin provider-agnostic LLM wrapper: any OpenAI-compatible chat endpoint (OpenRouter today)."""

import httpx

from portfolio_rag.config import settings

URL = "https://openrouter.ai/api/v1/chat/completions"


def chat(messages: list[dict], max_tokens: int = 1000) -> str:  # reasoning models spend part of this budget thinking
    if not settings.openrouter_api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not set (see .env.example)")
    response = httpx.post(
        URL,
        headers={"Authorization": f"Bearer {settings.openrouter_api_key}"},
        json={"model": settings.llm_model, "messages": messages, "max_tokens": max_tokens},
        timeout=60,
    )
    response.raise_for_status()
    choice = response.json()["choices"][0]
    if not choice["message"].get("content"):
        raise RuntimeError(f"{settings.llm_model} returned no answer (finish_reason={choice.get('finish_reason')})")
    return choice["message"]["content"]
