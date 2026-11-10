import os

# Tests must never send traces to the real Langfuse project (set before portfolio_rag is imported).
os.environ["TRACING_ENABLED"] = "false"
