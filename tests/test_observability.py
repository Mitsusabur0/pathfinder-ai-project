"""Privacy and request-correlation tests for the observability boundary.

The redactor must remove sensitive values recursively while preserving useful operational counters.
Request IDs accept only a bounded safe character set so they cannot inject log lines or headers.
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from rules_arbiter.api.health import DependencyStatus
from rules_arbiter.config import Settings
from rules_arbiter.main import create_app
from rules_arbiter.observability.logging import REDACTED, redact


def test_recursive_redaction_preserves_safe_metadata() -> None:
    """Sensitive keys disappear even when nested inside provider metadata."""

    value = {
        "request_id": "safe-id",
        "question": "private text",
        "nested": {"authorization_header": "secret", "duration_ms": 12},
    }
    assert redact(value) == {
        "request_id": "safe-id",
        "question": REDACTED,
        "nested": {"authorization_header": REDACTED, "duration_ms": 12},
    }


def test_request_id_is_echoed_or_safely_replaced() -> None:
    """A safe caller ID is reusable, while newline injection is replaced by a UUID."""

    app = create_app(Settings(environment="test", database_url="sqlite://", _env_file=None))
    app.state.readiness_checker = lambda: [DependencyStatus(name="fake", ready=True, code="ok")]
    with TestClient(app) as client:
        supplied = client.get("/health/live", headers={"X-Request-ID": "test-123"})
        assert supplied.headers["X-Request-ID"] == "test-123"

        unsafe = client.get("/health/live", headers={"X-Request-ID": "bad value"})
        assert unsafe.headers["X-Request-ID"] != "bad value"
