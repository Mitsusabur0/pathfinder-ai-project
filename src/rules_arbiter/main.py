"""Application composition root and local process entry point.

This module is the only place that wires configuration, logging, middleware, routes, and concrete
health checks together. The factory shape keeps tests isolated and prevents imports from connecting
to the database, Chroma, or OpenAI. Running the module starts Uvicorn with validated settings.
"""

from __future__ import annotations

import uvicorn
from fastapi import FastAPI

from rules_arbiter import __version__
from rules_arbiter.api.health import router as health_router
from rules_arbiter.api.questions import router as questions_router
from rules_arbiter.config import Settings, get_settings
from rules_arbiter.observability.logging import configure_logging
from rules_arbiter.observability.middleware import RequestIdMiddleware
from rules_arbiter.persistence.readiness import build_readiness_checker


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build an independently testable FastAPI application."""

    resolved = settings or get_settings()
    configure_logging(resolved.log_level)
    app = FastAPI(
        title="Rules Arbiter API",
        summary="Unofficial, citation-first GM Core rules research service.",
        description=(
            "Rules outcomes are Rules Answer, Clarification Needed, or Ruling Request. "
            "Operational failures use RFC 9457-style Problem Details. The question workflow "
            "remains unavailable until a validated corpus/application tuple is active."
        ),
        version=__version__,
        contact={"name": "Unofficial Rules Arbiter project"},
        license_info={"name": "MIT (software only)"},
    )
    app.state.settings = resolved
    app.state.readiness_checker = build_readiness_checker(resolved)
    app.add_middleware(RequestIdMiddleware)
    app.include_router(health_router)
    app.include_router(questions_router)
    return app


app = create_app()


def run() -> None:
    """Start the local development server using the validated bind configuration."""

    settings = get_settings()
    uvicorn.run("rules_arbiter.main:app", host=settings.bind_host, port=settings.bind_port)


if __name__ == "__main__":
    run()
