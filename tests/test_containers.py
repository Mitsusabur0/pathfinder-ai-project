"""Static container-policy tests that do not require a Docker daemon.

These checks cannot replace an image build, but they prevent common disclosure regressions: an
unpinned Chroma image, a published Chroma port, a writable source mount, or omission of private data
from the Docker build ignore file.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, cast

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_compose() -> dict[str, Any]:
    """Load the checked-in Compose structure for policy assertions."""

    return cast(
        dict[str, Any],
        yaml.safe_load((PROJECT_ROOT / "compose.yaml").read_text(encoding="utf-8")),
    )


def test_private_services_are_not_published() -> None:
    """Only the API may publish a loopback host port."""

    services = load_compose()["services"]
    assert "ports" not in services["chroma"]
    assert "ports" not in services["migrate"]
    assert services["api"]["ports"] == ["127.0.0.1:${RULES_ARBITER_BIND_PORT:-8000}:8000"]
    assert services["chroma"]["image"] == "chromadb/chroma:1.5.9"


def test_preparation_source_is_read_only_and_opt_in() -> None:
    """The PDF enters only the explicit preparation profile as a read-only bind."""

    prepare = load_compose()["services"]["prepare"]
    assert prepare["profiles"] == ["prepare"]
    source_mount = next(
        volume
        for volume in prepare["volumes"]
        if isinstance(volume, dict) and volume.get("type") == "bind"
    )
    assert source_mount["read_only"] is True
    assert source_mount["target"] == "/source/gm-core.pdf"


def test_build_context_excludes_source_and_private_artifacts() -> None:
    """Docker cannot accidentally copy licensed material into a layer."""

    patterns = set((PROJECT_ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines())
    assert {"*.pdf", "private", "data", "artifacts", ".env"} <= patterns
