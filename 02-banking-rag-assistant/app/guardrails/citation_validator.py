
"""Validate source citations in generated RAG answers."""

import re
from dataclasses import dataclass

from app.generation.context_builder import ContextSource


@dataclass
class CitationValidationResult:
    """Represent the result of citation validation."""

    is_valid: bool
    citations: list[ContextSource]
    invalid_source_ids: list[str]
    reason: str


class CitationValidator:
    """Validate generated citations against retrieved sources."""

    def validate(
        self,
        answer: str,
        sources: list[ContextSource],
    ) -> CitationValidationResult:

        # Extract citation identifiers such as [S1]
        source_ids = re.findall(r"\[(S\d+)\]", answer)

        # Remove duplicate citations while preserving order
        source_ids = list(dict.fromkeys(source_ids))

        source_map = {
            source.source_id: source
            for source in sources
        }

        invalid_ids = [
            source_id for source_id in source_ids
            if source_id not in source_map
        ]

        if invalid_ids:
            return CitationValidationResult(
                is_valid=False,
                citations=[],
                invalid_source_ids=invalid_ids,
                reason="Unknown source identifiers detected.",
            )

        if not source_ids:
            return CitationValidationResult(
                is_valid=False,
                citations=[],
                invalid_source_ids=[],
                reason="No source citations found.",
            )

        citations = [
            source_map[source_id]
            for source_id in source_ids
        ]

        return CitationValidationResult(
            is_valid=True,
            citations=citations,
            invalid_source_ids=[],
            reason="Source identifiers validated.",
        )
