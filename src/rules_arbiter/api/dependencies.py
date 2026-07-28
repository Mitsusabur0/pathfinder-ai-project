"""FastAPI dependency adapters for validated settings and one database session per request.

Routes depend on this boundary instead of constructing SQLAlchemy sessions directly. The generator
guarantees rollback/close behavior through ``session_scope`` and will later support deterministic
repository overrides in API tests.
"""

from __future__ import annotations

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from rules_arbiter.config import Settings, get_settings
from rules_arbiter.persistence.database import session_scope

SettingsDependency = Annotated[Settings, Depends(get_settings)]


def get_database_session(settings: SettingsDependency) -> Generator[Session, None, None]:
    """Yield exactly one configured SQLAlchemy session for an HTTP request."""

    yield from session_scope(settings.database_url, settings.sqlite_busy_timeout_ms)


DatabaseSession = Annotated[Session, Depends(get_database_session)]
