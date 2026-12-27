
"""Automated tests for deterministic evaluation metrics."""

import pytest

from evaluation.metrics import (
    normalize_text,
    retrieval_recall,
    citation_accuracy,
    citation_completeness,
    fact_coverage,
    average,
    latency_statistics,
)


@pytest.mark.parametrize(
    "original, expected",
    [
        ("INR 25,000", "inr 25000"),
        ("40 percent", "40%"),
        ("40 %", "40%"),
        ("Seven years", "7 years"),
        ("One business day", "1 business day"),
        ("12 months [S1]", "12 months"),
    ],
)
def test_normalization(original, expected):

    assert normalize_text(original) == expected


def test_complete_retrieval():

    expected = [
        {"filename": "KYC.pdf", "page_number": 5}
    ]

    assert retrieval_recall(expected, expected) == 1.0


def test_partial_retrieval():

    expected = [
        {"filename": "KYC.pdf", "page_number": 5},
        {"filename": "AML.pdf", "page_number": 3},
    ]

    assert retrieval_recall(
        expected,
        expected[:1],
    ) == 0.5


def test_missing_retrieval():

    expected = [
        {"filename": "KYC.pdf", "page_number": 5}
    ]

    assert retrieval_recall(expected, []) == 0.0


def test_citation_precision():

    expected = [
        {"filename": "KYC.pdf", "page_number": 5}
    ]

    actual = expected + [
        {"filename": "AML.pdf", "page_number": 3}
    ]

    assert citation_accuracy(expected, actual) == 0.5


def test_citation_completeness():

    expected = [
        {"filename": "KYC.pdf", "page_number": 5},
        {"filename": "AML.pdf", "page_number": 3},
    ]

    assert citation_completeness(
        expected,
        expected[:1],
    ) == 0.5


def test_fact_coverage_complete():

    result = fact_coverage(
        "The minimum income is INR 25,000 [S1].",
        ["25000"],
    )

    assert result["score"] == 1.0


def test_fact_coverage_partial():

    result = fact_coverage(
        "The minimum credit score is 650.",
        ["650", "40%"],
    )

    assert result["score"] == 0.5
    assert result["missing_facts"] == ["40%"]


def test_numeric_boundary():

    result = fact_coverage(
        "The amount is 250000.",
        ["25000"],
    )

    assert result["score"] == 0.0


def test_average_excludes_missing():

    assert average([1.0, None, 0.0]) == 0.5


def test_latency_statistics():

    result = latency_statistics(
        [100, 200, 300]
    )

    assert result["count"] == 3
    assert result["mean_ms"] == 200.0
    assert result["p50_ms"] == 200.0
    assert result["maximum_ms"] == 300.0
