# API image: slim, non-root, embedding models baked in. Secrets come from the platform at runtime, never the image.
FROM astral/uv:0.12.5-python3.12-trixie-slim

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_SYNC=1 \
    FASTEMBED_CACHE_PATH=/app/models \
    PYTHONUNBUFFERED=1

# Dependencies first, so code changes don't reinstall them
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
RUN uv sync --frozen --no-dev

# Download both embedding models at build time: no ~130 MB download on every machine start
RUN uv run python -c "from fastembed import TextEmbedding, SparseTextEmbedding; \
TextEmbedding('BAAI/bge-small-en-v1.5'); SparseTextEmbedding('Qdrant/bm25')"

RUN useradd --system --no-create-home app && chown -R app /app
USER app

EXPOSE 8080
# --no-access-log: access logs would store visitors' IP addresses
# Run straight from the venv: uv isn't needed at runtime (and the non-root user has no home for uv's cache).
CMD ["/app/.venv/bin/uvicorn", "portfolio_rag.api:app", "--host", "0.0.0.0", "--port", "8080", "--no-access-log"]
