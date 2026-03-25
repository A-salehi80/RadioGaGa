# ── Stage 1: builder ──────────────────────────────────────────
FROM python:3.13-slim AS builder

WORKDIR /app

# install uv — much faster than pip
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# copy dependency files first — layer cache optimization
# only reinstalls when pyproject.toml or lockfile changes
COPY pyproject.toml .
COPY uv.lock* .

# install dependencies into a virtual environment
RUN uv venv /app/.venv && \
    uv sync --frozen --no-dev --no-cache

# ── Stage 2: runtime ──────────────────────────────────────────
FROM python:3.13-slim AS runtime

# create non-root user — never run as root in production
RUN groupadd -r appuser && useradd -r -g appuser appuser

WORKDIR /app

# copy only the virtual environment from builder — not the build tools
COPY --from=builder /app/.venv /app/.venv

# copy application source
COPY src/ ./src/

# copy alembic files
COPY migrations/ ./migrations/
COPY alembic.ini .

# set environment variables
ENV PYTHONPATH=/app/src \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

# switch to non-root user
USER appuser

EXPOSE 8000

# use exec form — signals go directly to uvicorn, not a shell
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]