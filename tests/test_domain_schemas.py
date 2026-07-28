"""Boundary-schema tests for strict input and discriminated response outcomes.

The response types are intentionally mutually exclusive. Tests use invented citation data and do not
include source-derived text, keeping the repository safe to distribute.
"""

from __future__ import annotations

import pytest
from pydantic import TypeAdapter, ValidationError

from rules_arbiter.domain.schemas import QuestionOutcome, QuestionRequest


def test_question_is_trimmed_and_bounded() -> None:
    """Normalize harmless surrounding space but reject content-free input."""

    assert QuestionRequest(question="  synthetic question  ").question == "synthetic question"
    with pytest.raises(ValidationError):
        QuestionRequest(question="   ")
    with pytest.raises(ValidationError):
        QuestionRequest(question="x" * 2_001)


def test_outcome_discriminator_rejects_mixed_or_unknown_payload() -> None:
    """Only one known semantic result shape may cross the public boundary."""

    adapter: TypeAdapter[QuestionOutcome] = TypeAdapter(QuestionOutcome)
    with pytest.raises(ValidationError):
        adapter.validate_python({"outcome": "invented_answer"})
    with pytest.raises(ValidationError):
        adapter.validate_python(
            {
                "outcome": "clarification_needed",
                "question": "Which synthetic case?",
                "why_it_matters": "The branch changes.",
                "citation_ids": [],
                "citations": [],
                "answer": "This field belongs to a different outcome.",
                "corpus": {
                    "channel": "development",
                    "corpus_version_id": "corpus-test",
                    "retrieval_contract_id": "retrieval-test",
                    "application_contract_id": "application-test",
                },
            }
        )
