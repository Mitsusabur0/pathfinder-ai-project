"""Synthetic unit tests for deterministic preflight helpers.

The real PDF preflight is intentionally a local ignored operation. These tests cover hashing and
outline counting with synthetic files/data so CI can verify core behavior without licensed input.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from rules_arbiter.preparation.preflight import outline_count, sha256_bytes


def test_incremental_hash_matches_standard_digest(tmp_path: Path) -> None:
    """Chunked hashing must produce the canonical SHA-256 value."""

    content = b"synthetic source bytes" * 100
    path = tmp_path / "synthetic.bin"
    path.write_bytes(content)
    assert sha256_bytes(path) == hashlib.sha256(content).hexdigest()


def test_outline_count_ignores_nested_list_containers() -> None:
    """Only destinations count, regardless of hierarchy depth."""

    assert outline_count([object(), [object(), [object(), object()]], object()]) == 5
