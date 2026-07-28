"""Concrete readiness probes for SQLite, Chroma, and the configured channel tuple.

Checks report compact codes rather than exception strings, preventing file paths, host details, or
driver messages from crossing the API. Channel readiness requires an application contract because
the public question workflow cannot safely run on a corpus-only development activation.
"""

from __future__ import annotations

from collections.abc import Callable

import httpx
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError

from rules_arbiter.api.health import DependencyStatus
from rules_arbiter.config import Settings
from rules_arbiter.persistence.database import build_session_factory
from rules_arbiter.persistence.models import CorpusChannel


def build_readiness_checker(settings: Settings) -> Callable[[], list[DependencyStatus]]:
    """Bind validated settings into the synchronous health-check contract."""

    def check() -> list[DependencyStatus]:
        statuses: list[DependencyStatus] = []
        factory = build_session_factory(settings.database_url, settings.sqlite_busy_timeout_ms)
        try:
            with factory() as session:
                session.execute(text("SELECT 1"))
                statuses.append(DependencyStatus(name="database", ready=True, code="ok"))
                channel = session.scalar(
                    select(CorpusChannel).where(CorpusChannel.name == settings.channel)
                )
                if channel is None:
                    statuses.append(
                        DependencyStatus(name="channel", ready=False, code="channel_not_activated")
                    )
                elif channel.application_contract_id is None:
                    statuses.append(
                        DependencyStatus(
                            name="channel", ready=False, code="application_contract_missing"
                        )
                    )
                else:
                    statuses.append(DependencyStatus(name="channel", ready=True, code="ok"))
        except SQLAlchemyError:
            statuses.extend(
                [
                    DependencyStatus(name="database", ready=False, code="database_unavailable"),
                    DependencyStatus(name="channel", ready=False, code="channel_unverifiable"),
                ]
            )

        try:
            response = httpx.get(
                f"http://{settings.chroma_host}:{settings.chroma_port}/api/v2/heartbeat",
                timeout=0.75,
            )
            response.raise_for_status()
            statuses.append(DependencyStatus(name="chroma", ready=True, code="ok"))
        except httpx.HTTPError:
            statuses.append(DependencyStatus(name="chroma", ready=False, code="chroma_unavailable"))
        return statuses

    return check
