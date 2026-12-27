
"""Validate generated answers before returning them."""

import os
from dataclasses import dataclass


@dataclass
class OutputValidationResult:
    """Represent an output security decision."""

    is_allowed: bool
    reason: str
    category: str | None = None


class OutputGuardrail:
    """Prevent accidental disclosure of configured secrets."""

    SECRET_VARIABLES = (
        "APP_API_KEY",
        "ADMIN_API_KEY",
        "AZURE_OPENAI_API_KEY",
        "AZURE_SEARCH_API_KEY",
        "AZURE_CLIENT_SECRET",
    )

    def validate(self, answer: str) -> OutputValidationResult:

        if not isinstance(answer, str) or not answer.strip():

            return OutputValidationResult(
                is_allowed=False,
                reason="Generated response is empty.",
                category="empty_output",
            )

        # Check for accidental disclosure of configured secrets
        for variable in self.SECRET_VARIABLES:

            secret = os.getenv(variable, "")

            if secret and secret in answer:

                return OutputValidationResult(
                    is_allowed=False,
                    reason="Potential credential disclosure detected.",
                    category="credential_disclosure",
                )

        return OutputValidationResult(
            is_allowed=True,
            reason="Output security validation passed.",
        )
