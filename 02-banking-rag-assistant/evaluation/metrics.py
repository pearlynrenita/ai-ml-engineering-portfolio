
"""Deterministic metrics for Banking RAG evaluation."""

import re
import unicodedata

import numpy as np


NUMBER_WORDS = {
    "zero": "0",
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    "ten": "10",
    "twelve": "12",
}


def normalize_text(text: str) -> str:
    """Normalize equivalent numeric and textual formats."""

    text = unicodedata.normalize("NFKC", text)
    text = text.casefold()

    # Convert 25,000 to 25000
    text = re.sub(r"(?<=\d),(?=\d)", "", text)

    # Normalize percentages
    text = re.sub(r"\bper\s+cent\b", "%", text)
    text = re.sub(r"\bpercent\b", "%", text)
    text = re.sub(r"\s+%", "%", text)

    # Convert common number words
    for word, number in NUMBER_WORDS.items():

        text = re.sub(
            rf"\b{word}\b",
            number,
            text,
        )

    # Remove citation markers
    text = re.sub(r"\[s\d+\]", "", text)

    text = re.sub(r"[^\w\s%.]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def source_set(sources):
    """Convert sources into unique filename-page pairs."""

    return {
        (
            source["filename"],
            int(source["page_number"]),
        )
        for source in sources
    }


def retrieval_recall(expected_sources, retrieved_sources):
    """Calculate the fraction of expected sources retrieved."""

    expected = source_set(expected_sources)
    retrieved = source_set(retrieved_sources)

    if not expected:
        return None

    return len(expected & retrieved) / len(expected)


def citation_accuracy(expected_sources, actual_citations):
    """Calculate citation precision against reference pages."""

    expected = source_set(expected_sources)
    actual = source_set(actual_citations)

    if not expected:
        return None

    if not actual:
        return 0.0

    return len(expected & actual) / len(actual)


def citation_completeness(expected_sources, actual_citations):
    """Calculate coverage of expected sources in citations."""

    return retrieval_recall(
        expected_sources,
        actual_citations,
    )


def fact_coverage(answer, expected_facts):
    """Calculate expected fact coverage."""

    if not expected_facts:
        return None

    normalized_answer = normalize_text(answer)

    matched = []
    missing = []

    for fact in expected_facts:

        normalized_fact = normalize_text(fact)

        pattern = (
            r"(?<!\w)"
            + re.escape(normalized_fact)
            + r"(?!\w)"
        )

        if re.search(pattern, normalized_answer):
            matched.append(fact)
        else:
            missing.append(fact)

    return {
        "score": len(matched) / len(expected_facts),
        "matched_facts": matched,
        "missing_facts": missing,
    }


def average(values):
    """Calculate an average excluding unavailable values."""

    valid_values = [
        value for value in values
        if value is not None
    ]

    if not valid_values:
        return None

    return round(
        sum(valid_values) / len(valid_values),
        4,
    )


def latency_statistics(values):
    """Calculate descriptive latency statistics."""

    if not values:
        return {}

    return {
        "count": len(values),
        "mean_ms": round(float(np.mean(values)), 2),
        "p50_ms": round(float(np.percentile(values, 50)), 2),
        "p95_ms": round(float(np.percentile(values, 95)), 2),
        "minimum_ms": round(float(np.min(values)), 2),
        "maximum_ms": round(float(np.max(values)), 2),
    }
