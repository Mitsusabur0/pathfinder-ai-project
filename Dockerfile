# syntax=docker/dockerfile:1.7
# Multi-target image for the lean API/migration runtime and isolated preparation toolchain.
# The source PDF and derived artifacts are runtime mounts only and can never enter an image layer.

FROM ghcr.io/astral-sh/uv:0.11.32 AS uv-bin

FROM python:3.12.13-slim-bookworm AS base
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:${PATH}"

RUN groupadd --system --gid 10001 appuser \
    && useradd --system --uid 10001 --gid appuser --home-dir /home/appuser --create-home appuser
COPY --from=uv-bin /uv /uvx /bin/
WORKDIR /app

# Dependency metadata changes less often than source, so this layer remains reusable.
COPY pyproject.toml uv.lock README.md LICENSE ./
RUN uv sync --frozen --no-dev --no-install-project

COPY alembic.ini ./
COPY config ./config
COPY migrations ./migrations
COPY src ./src
RUN uv sync --frozen --no-dev \
    && mkdir -p /app/private /home/appuser/.cache \
    && chown -R appuser:appuser /app /home/appuser

FROM base AS api
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=5 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live', timeout=2)"]
CMD ["uvicorn", "rules_arbiter.main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM base AS preparation
USER root
RUN uv sync --frozen --no-dev --extra preparation \
    && chown -R appuser:appuser /app /home/appuser
USER appuser
ENV HF_HOME=/home/appuser/.cache/huggingface \
    RULES_ARBITER_DOCLING_ARTIFACTS_PATH=/home/appuser/.cache/huggingface/docling-artifacts \
    HF_HUB_DISABLE_TELEMETRY=1 \
    DO_NOT_TRACK=1
CMD ["python", "-m", "rules_arbiter.preparation.preflight", "/source/gm-core.pdf"]
