"""Langfuse tracing: one trace per visitor question.

chat-response (trace)
└─ answer-question (span)
   ├─ retrieve-chunks (retriever)
   └─ generate-answer (generation: model, messages, tokens, cost)

Never sends IP addresses. Emails (other than Eduardo's public one) and phone-like numbers are masked.
"""

import re
from typing import Any

from langfuse import Langfuse

from portfolio_rag.config import settings

PUBLIC_EMAIL = "eduardoluisvp99@gmail.com"
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")  # domain ends in a word char, so a sentence's full stop isn't swallowed
PHONE = re.compile(r"\+?\d[\d\s().-]{7,}\d")  # 9+ digits with separators; dates like 2017/2018 don't match


def mask(*, data: Any, **kwargs: Any) -> Any:
    """Redact personal data a visitor might type, before anything leaves the server."""
    if isinstance(data, str):
        data = EMAIL.sub(lambda m: m.group() if m.group() == PUBLIC_EMAIL else "[email]", data)
        return PHONE.sub("[phone]", data)
    if isinstance(data, dict):
        return {k: mask(data=v) for k, v in data.items()}
    if isinstance(data, list):
        return [mask(data=v) for v in data]
    return data


# Built from our settings (which read .env) rather than get_client(), which only reads the process environment.
langfuse = Langfuse(
    public_key=settings.langfuse_public_key or None,
    secret_key=settings.langfuse_secret_key or None,
    base_url=settings.langfuse_base_url,
    tracing_enabled=settings.tracing_enabled and bool(settings.langfuse_public_key and settings.langfuse_secret_key),
    environment=settings.environment,
    mask=mask,
)
