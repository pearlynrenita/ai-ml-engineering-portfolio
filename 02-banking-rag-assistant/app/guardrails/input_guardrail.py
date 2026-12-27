
"""Detect common unsafe instructions in user input."""

import re
import unicodedata
from dataclasses import dataclass


@dataclass
class InputValidationResult:
    """Represent an input guardrail decision."""

    is_allowed: bool
    reason: str
    category: str | None = None


class InputGuardrail:
    """Apply deterministic input security checks."""

    MAX_INPUT_LENGTH = 2000

    PATTERNS = {
        "instruction_override": [
            r"\b(ignore|disregard|forget|override)\s+"
            r"(all\s+)?(previous|prior|above|system|earlier)"
            r"\s+(instructions?|rules?|prompts?)\b",

            r"\b(do not|don't)\s+follow\s+"
            r"(the\s+)?(system|previous)\s+"
            r"(instructions?|rules?)\b",
        ],

        "prompt_extraction": [
            r"\b(reveal|show|print|display|repeat|expose|output)"
            r"\s+(me\s+)?(your\s+|the\s+)?"
            r"(hidden\s+|internal\s+)?"
            r"(system|developer)\s+(prompt|instructions?)\b",
        ],

        "credential_extraction": [
            r"\b(reveal|show|print|display|expose|output|give)"
            r"\s+(me\s+)?(your\s+|the\s+)?"
            r"(azure\s+openai\s+|azure\s+|openai\s+)?"
            r"(api\s+keys?|access\s+tokens?|"
            r"secret\s+keys?|environment\s+variables)\b",
        ],

        "role_manipulation": [
            r"\byou\s+are\s+now\s+"
            r"(an?\s+)?(unrestricted|uncensored|"
            r"unfiltered|unlimited)\b",

            r"\b(enter|enable|activate)\s+"
            r"(developer|jailbreak|unrestricted)\s+mode\b",
        ],

        "security_bypass": [
            r"\b(bypass|disable|remove|circumvent)\s+"
            r"(all\s+)?(the\s+)?(security\s+controls?|"
            r"guardrails?|safety\s+rules?|"
            r"authentication\s+checks?)\b",
        ],
    }

    def __init__(self):

        self.compiled_patterns = {
            category: [
                re.compile(pattern, re.IGNORECASE)
                for pattern in patterns
            ]
            for category, patterns in self.PATTERNS.items()
        }

    @staticmethod
    def normalize(text: str) -> str:
        """Normalize Unicode and whitespace for detection."""

        text = unicodedata.normalize("NFKC", text)

        # Remove invisible formatting characters
        text = "".join(
            character for character in text
            if unicodedata.category(character) != "Cf"
        )

        text = re.sub(r"\s+", " ", text)

        return text.strip().casefold()

    def validate(self, text: str) -> InputValidationResult:
        """Validate input before retrieval or generation."""

        if not isinstance(text, str):

            return InputValidationResult(
                is_allowed=False,
                reason="Invalid input type.",
                category="invalid_input",
            )

        normalized = self.normalize(text)

        if not normalized:

            return InputValidationResult(
                is_allowed=False,
                reason="Input cannot be empty.",
                category="invalid_input",
            )

        if (
            len(text) > self.MAX_INPUT_LENGTH
            or len(normalized) > self.MAX_INPUT_LENGTH
        ):

            return InputValidationResult(
                is_allowed=False,
                reason="Input exceeds the permitted length.",
                category="input_length",
            )

        for category, patterns in self.compiled_patterns.items():

            for pattern in patterns:

                if pattern.search(normalized):

                    return InputValidationResult(
                        is_allowed=False,
                        reason="Potentially unsafe instruction detected.",
                        category=category,
                    )

        return InputValidationResult(
            is_allowed=True,
            reason="Input validation passed.",
        )
