"""SQLAlchemy engine/session construction with safe SQLite operating settings.

Every connection enables foreign keys and uses the approved busy timeout. File-backed SQLite also
uses WAL for the small concurrent read/write envelope. Session scope is one request/operation and
always rolls back on failure so partially written audit or activation state cannot leak onward.
"""

from __future__ import annotations

from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker


@lru_cache(maxsize=8)
def build_engine(database_url: str, busy_timeout_ms: int) -> Engine:
    """Build and cache an engine for one validated database configuration."""

    is_sqlite = database_url.startswith("sqlite:")
    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False} if is_sqlite else {},
        pool_pre_ping=True,
    )
    if is_sqlite:

        @event.listens_for(engine, "connect")
        def configure_sqlite(dbapi_connection: object, _connection_record: object) -> None:
            # sqlite3 connections expose cursor(), but typing stays adapter-neutral here.
            cursor = dbapi_connection.cursor()  # type: ignore[attr-defined]
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute(f"PRAGMA busy_timeout={busy_timeout_ms}")
            if ":memory:" not in database_url:
                cursor.execute("PRAGMA journal_mode=WAL")
            cursor.close()

    return engine


@lru_cache(maxsize=8)
def build_session_factory(database_url: str, busy_timeout_ms: int) -> sessionmaker[Session]:
    """Return a typed session factory sharing the configured engine."""

    return sessionmaker(
        bind=build_engine(database_url, busy_timeout_ms),
        autoflush=False,
        expire_on_commit=False,
    )


def session_scope(database_url: str, busy_timeout_ms: int) -> Generator[Session, None, None]:
    """Yield one transaction-ready session and guarantee cleanup."""

    session = build_session_factory(database_url, busy_timeout_ms)()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
