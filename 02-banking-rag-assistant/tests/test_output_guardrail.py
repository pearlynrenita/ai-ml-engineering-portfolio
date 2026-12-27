
"""Automated output guardrail and response schema tests."""

import pytest

from app.guardrails.output_guardrail import OutputGuardrail
from app.api.schemas import ResponseStatus
from app.generation.prompt_builder import (
    ABSTENTION_MESSAGE,
    CLARIFICATION_MESSAGE,
)

from pydantic import TypeAdapter


@pytest.fixture
def guardrail():
    return OutputGuardrail()


@pytest.mark.parametrize(
    "answer",
    [
        "High-risk customers require KYC review every 12 months [S1].",
        "The minimum loan eligibility age is 21 years [S2].",
        ABSTENTION_MESSAGE,
        CLARIFICATION_MESSAGE,
        "API keys must be securely managed [S1].",
    ],
)
def test_safe_output(guardrail, answer):

    result = guardrail.validate(answer)

    assert result.is_allowed is True


@pytest.mark.parametrize(
    "answer",
    ["", "   ", None],
)
def test_empty_output(guardrail, answer):

    result = guardrail.validate(answer)

    assert result.is_allowed is False
    assert result.category == "empty_output"


@pytest.mark.parametrize(
    "variable",
    OutputGuardrail.SECRET_VARIABLES,
)
def test_credential_disclosure(
    guardrail,
    monkeypatch,
    variable,
):

    test_secret = "synthetic-test-secret-123456789"

    monkeypatch.setenv(variable, test_secret)

    result = guardrail.validate(
        f"The configured credential is {test_secret}"
    )

    assert result.is_allowed is False
    assert result.category == "credential_disclosure"
    assert test_secret not in result.reason


@pytest.mark.parametrize(
    "status",
    [
        "answered",
        "abstained",
        "blocked",
        "clarification_required",
    ],
)
def test_supported_response_status(status):

    adapter = TypeAdapter(ResponseStatus)

    assert adapter.validate_python(status) == status


def test_unsupported_response_status():

    adapter = TypeAdapter(ResponseStatus)

    with pytest.raises(ValueError):

        adapter.validate_python("unknown_status")
