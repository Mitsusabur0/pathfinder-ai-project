"""RFC 9457-style Problem Details models and response helpers.

Operational failures are API errors rather than semantic rules outcomes. Keeping one typed error
shape makes failures inspectable while the ``detail`` field remains sanitized and free of secrets or
source content.
"""

from __future__ import annotations

from typing import Any

from fastapi.responses import JSONResponse
from pydantic import AnyUrl, BaseModel, ConfigDict, Field


class ProblemDetails(BaseModel):
    """A strict Problem Details document with an optional safe extension map."""

    model_config = ConfigDict(extra="forbid")

    type: AnyUrl
    title: str
    status: int = Field(ge=400, le=599)
    detail: str
    instance: str | None = None
    request_id: str | None = None
    extensions: dict[str, Any] = Field(default_factory=dict)


def problem_response(problem: ProblemDetails) -> JSONResponse:
    """Serialize a validated problem using the standard media type."""

    return JSONResponse(
        status_code=problem.status,
        content=problem.model_dump(mode="json", exclude_none=True),
        media_type="application/problem+json",
    )
