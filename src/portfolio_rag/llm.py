"""Thin provider-agnostic LLM wrapper: any OpenAI-compatible chat endpoint (OpenRouter today)."""

import httpx

from portfolio_rag.config import settings
from portfolio_rag.tracing import langfuse

URL = "https://openrouter.ai/api/v1/chat/completions"


class EmptyAnswer(RuntimeError):
    """The model returned no text, e.g. blocked by the provider's content filter."""


def chat(messages: list[dict], max_tokens: int = 1000, model: str | None = None) -> tuple[str, dict]:
    """Return (answer text, usage incl. tokens and cost in USD). max_tokens leaves room for reasoning models."""
    if not settings.openrouter_api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not set (see .env.example)")
    model = model or settings.llm_model
    with langfuse.start_as_current_observation(
        as_type="generation", name="generate-answer", model=model, input=messages,
        model_parameters={"max_tokens": max_tokens},
    ) as generation:
        response = httpx.post(
            URL,
            headers={"Authorization": f"Bearer {settings.openrouter_api_key}"},
            json={"model": model, "messages": messages, "max_tokens": max_tokens, "usage": {"include": True}},
            timeout=60,
        )
        response.raise_for_status()
        body = response.json()
        choice = body["choices"][0]
        usage = body.get("usage", {})
        cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
        generation.update(
            output=choice["message"].get("content"),
            # each token in exactly one bucket: cached input tokens are not also counted as input
            usage_details={"input": usage.get("prompt_tokens", 0) - cached, "output": usage.get("completion_tokens", 0),
                           **({"cache_read_input_tokens": cached} if cached else {})},
            # OpenRouter reports the real billed cost; ingested cost beats Langfuse's own price table
            **({"cost_details": {"total": usage["cost"]}} if usage.get("cost") is not None else {}),
            metadata={
                "finish_reason": choice.get("finish_reason"),
                "provider": body.get("provider"),
                # thinking is part of output tokens and cost; record it so unexpectedly long generations can be explained
                "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                **({"reasoning": choice["message"]["reasoning"]} if choice["message"].get("reasoning") else {}),
            },
        )
        if not choice["message"].get("content"):
            raise EmptyAnswer(f"{model} returned no answer (finish_reason={choice.get('finish_reason')})")
    return choice["message"]["content"], usage
