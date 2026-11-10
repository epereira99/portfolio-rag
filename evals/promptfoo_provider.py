"""Promptfoo provider: answer a golden question with one candidate model, using the pre-retrieved chunks."""

import json
import time

from portfolio_rag.generation import build_prompt, reply
from portfolio_rag.tracing import langfuse


def call_api(prompt: str, options: dict, context: dict) -> dict:
    v = context["vars"]
    messages, _ = build_prompt(v["query"], json.loads(v["chunks_json"]))
    start = time.monotonic()
    try:
        text, usage = reply(messages, model=options["config"]["model"])
    except Exception as e:  # report as a failed test instead of crashing the whole run
        return {"error": f"{type(e).__name__}: {e}"}
    finally:
        langfuse.flush()
    return {
        "output": text,
        "latencyMs": round((time.monotonic() - start) * 1000),
        "cost": usage.get("cost"),
        "tokenUsage": {
            "prompt": usage.get("prompt_tokens"),
            "completion": usage.get("completion_tokens"),
            "total": usage.get("total_tokens"),
            "numRequests": 1,
        },
    }
