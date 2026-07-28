"""Question endpoint contract placeholder for the Phase 1 service skeleton.

The endpoint is declared now so generated OpenAPI exposes the three discriminated outcomes and the
typed error contract. It deliberately returns 503 until Phase 3 connects the validated retrieval and
bounded-generation workflow; accepting a question without that evidence path would be unsafe.
"""

from __future__ import annotations

from fastapi import APIRouter, Request
from starlette.responses import Response

from rules_arbiter.api.problems import ProblemDetails, problem_response
from rules_arbiter.domain.schemas import QuestionOutcome, QuestionRequest

router = APIRouter(prefix="/v1", tags=["questions"])


@router.post(
    "/questions",
    response_model=QuestionOutcome,
    responses={
        422: {"model": ProblemDetails, "description": "Invalid or unsupported request."},
        503: {"model": ProblemDetails, "description": "Validated question workflow unavailable."},
    },
    summary="Ask a rules question",
    description=(
        "Returns exactly one Rules Answer, Clarification Needed, or Ruling Request after the "
        "Phase 3 workflow is available. Phase 1 exposes the contract but fails closed."
    ),
)
def ask_question(payload: QuestionRequest, request: Request) -> Response:
    """Refuse premature execution while still validating the public request schema."""

    del payload  # Validation has occurred; retaining or logging the raw question is unnecessary.
    return problem_response(
        ProblemDetails(
            type="https://rules-arbiter.local/problems/workflow-unavailable",
            title="Question workflow is unavailable",
            status=503,
            detail="No validated corpus and bounded answer workflow are active.",
            instance=str(request.url.path),
            request_id=getattr(request.state, "request_id", None),
            extensions={"code": "workflow_unavailable"},
        )
    )
