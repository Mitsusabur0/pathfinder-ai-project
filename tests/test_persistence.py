"""Persistence tests for SQLite safety pragmas and reproducible Alembic history.

The migration test upgrades an empty temporary database and asks Alembic to compare the live schema
with SQLAlchemy metadata. This catches broken revisions and model/migration drift without touching
the developer's private database.
"""

from __future__ import annotations

import os
import sqlite3
import subprocess
import sys
from pathlib import Path

from sqlalchemy import text

from rules_arbiter.persistence.database import build_engine


def test_sqlite_enables_foreign_keys_and_busy_timeout(tmp_path: Path) -> None:
    """Every runtime connection receives the approved concurrency/integrity pragmas."""

    database_url = f"sqlite:///{(tmp_path / 'pragmas.sqlite3').as_posix()}"
    with build_engine(database_url, 7_000).connect() as connection:
        assert connection.scalar(text("PRAGMA foreign_keys")) == 1
        assert connection.scalar(text("PRAGMA busy_timeout")) == 7_000
        assert connection.scalar(text("PRAGMA journal_mode")) == "wal"


def test_initial_migration_upgrades_empty_database_without_drift(tmp_path: Path) -> None:
    """The committed migration is executable and exactly matches model metadata."""

    database_path = tmp_path / "migration.sqlite3"
    environment = os.environ.copy()
    environment["RULES_ARBITER_DATABASE_URL"] = f"sqlite:///{database_path.as_posix()}"
    for arguments in (["upgrade", "head"], ["check"]):
        subprocess.run(
            [sys.executable, "-m", "alembic", *arguments],
            check=True,
            capture_output=True,
            text=True,
            env=environment,
        )

    with sqlite3.connect(database_path) as connection:
        table_names = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )
        }
    assert {
        "source_documents",
        "corpus_channels",
        "request_audits",
        "alembic_version",
    } <= table_names
