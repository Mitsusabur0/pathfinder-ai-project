"""Liveness and readiness endpoints with intentionally different semantics.

Liveness proves only that the HTTP process can respond. Readiness aggregates database, Chroma, and
channel/contract checks and returns 503 until every required dependency is coherent. A newly cloned
Phase 1 service therefore stays live but honestly not ready before corpus activation.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Annotated, Literal, Protocol

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, ConfigDict
from starlette.responses import Response

from rules_arbiter.api.problems import ProblemDetails, problem_response

router = APIRouter(tags=["health"])


class DependencyStatus(BaseModel):
    """A content-free readiness result for one dependency boundary."""

    model_config = ConfigDict(extra="forbid")

    name: str
    ready: bool
    code: str


class ReadinessReport(BaseModel):
    """All readiness evidence, including failed checks, for local operations."""

    model_config = ConfigDict(extra="forbid")

    status: Literal["ready", "not_ready"]
    checks: list[DependencyStatus]


class ReadinessChecker(Protocol):
    """Port implemented by persistence/retrieval adapters and simple test fakes."""

    def __call__(self) -> list[DependencyStatus]: ...


def _unconfigured_checker() -> list[DependencyStatus]:
    """Fail closed until application construction injects real dependency checks."""

    return [DependencyStatus(name="application", ready=False, code="checks_not_configured")]


def get_readiness_checker(request: Request) -> ReadinessChecker:
    """Read the process-level checker installed by the application factory."""

    checker: Callable[[], list[DependencyStatus]] | None = getattr(
        request.app.state, "readiness_checker", None
    )
    return checker or _unconfigured_checker


@router.get("/health/live", summary="Process liveness")
def liveness() -> dict[str, str]:
    """Return success without consulting downstream services."""

    return {"status": "alive"}


@router.get(
    "/health/ready",
    response_model=ReadinessReport,
    responses={503: {"model": ProblemDetails, "description": "Dependencies are not ready."}},
    summary="Dependency and active-corpus readiness",
)
def readiness(
    request: Request,
    checker: Annotated[ReadinessChecker, Depends(get_readiness_checker)],
) -> ReadinessReport | Response:
    """Return 200 only when every configured readiness check passes."""

    checks = checker()
    if checks and all(check.ready for check in checks):
        return ReadinessReport(status="ready", checks=checks)
    failed_codes = [check.code for check in checks if not check.ready]
    return problem_response(
        ProblemDetails(
            type="https://rules-arbiter.local/problems/not-ready",
            title="Service is not ready",
            status=503,
            detail="One or more required dependencies or corpus contracts are unavailable.",
            instance=str(request.url.path),
            request_id=getattr(request.state, "request_id", None),
            extensions={"failed_checks": failed_codes},
        )
    )
