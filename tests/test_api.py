"""API contract tests for liveness, honest readiness, errors, and OpenAPI.

Readiness uses injected synthetic checks, demonstrating the transport behavior independently of a
real corpus or Chroma service. The question route validates input but fails closed in Phase 1.
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from rules_arbiter.api.health import DependencyStatus
from rules_arbiter.config import Settings
from rules_arbiter.main import create_app


def build_client(checks: list[DependencyStatus]) -> TestClient:
    """Create an isolated app with deterministic readiness evidence."""

    app = create_app(Settings(environment="test", database_url="sqlite://", _env_file=None))
    app.state.readiness_checker = lambda: checks
    return TestClient(app)


def test_liveness_does_not_depend_on_readiness() -> None:
    """The process can be alive while its required corpus is unavailable."""

    with build_client(
        [DependencyStatus(name="channel", ready=False, code="channel_not_activated")]
    ) as client:
        assert client.get("/health/live").json() == {"status": "alive"}
        response = client.get("/health/ready")
        assert response.status_code == 503
        assert response.headers["content-type"].startswith("application/problem+json")
        assert response.json()["extensions"]["failed_checks"] == ["channel_not_activated"]


def test_readiness_succeeds_only_when_every_check_passes() -> None:
    """A complete healthy set returns a typed readiness report."""

    checks = [
        DependencyStatus(name="database", ready=True, code="ok"),
        DependencyStatus(name="channel", ready=True, code="ok"),
        DependencyStatus(name="chroma", ready=True, code="ok"),
    ]
    with build_client(checks) as client:
        response = client.get("/health/ready")
        assert response.status_code == 200
        assert response.json()["status"] == "ready"


def test_question_contract_is_documented_but_fails_closed() -> None:
    """Phase 1 exposes the union contract without pretending the workflow exists."""

    with build_client([]) as client:
        response = client.post("/v1/questions", json={"question": "Synthetic question?"})
        assert response.status_code == 503
        assert response.json()["extensions"]["code"] == "workflow_unavailable"

        schema = client.get("/openapi.json").json()
        operation = schema["paths"]["/v1/questions"]["post"]
        assert set(operation["responses"]) >= {"200", "422", "503"}
