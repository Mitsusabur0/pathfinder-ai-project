# Rules Arbiter

Rules Arbiter is an unofficial, citation-first Pathfinder Second Edition rules research project.
It is designed to answer only from a locally prepared, provenance-preserving GM Core corpus and
to distinguish explicit rules from GM judgment.

The project is in Phase 1. No rules text, corpus, vectors, or source-derived reports are intended
for Git distribution. The checked-in software is MIT licensed; source and rules-data rights are
handled separately as described in [docs/LICENSING.md](docs/LICENSING.md).

## Local quality check

After installing `uv`, run:

```console
uv sync --locked --group dev --extra preparation
uv run python scripts/quality.py
```

The API can then be started with `uv run uvicorn rules_arbiter.main:app`. Until a validated
development corpus is activated, `/health/live` is healthy and `/health/ready` deliberately
returns 503.
