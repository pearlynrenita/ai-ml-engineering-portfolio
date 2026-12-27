
"""Verify live Azure-backed Banking RAG API endpoints."""

import os
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

BASE_URL = "http://127.0.0.1:8000"

ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "")
APP_API_KEY = os.getenv("APP_API_KEY", "")

def main():

    passed = 0
    failures = []

    def run_test(name, method, endpoint, expected_status,
                 validator=None, **kwargs):

        nonlocal passed

        print(f"\nTEST: {name}")
        print("-" * 60)

        start = time.perf_counter()

        try:

            response = client.request(
                method,
                endpoint,
                **kwargs,
            )

            elapsed_ms = (
                time.perf_counter() - start
            ) * 1000

            print(f"HTTP status: {response.status_code}")
            print(f"Latency: {elapsed_ms:.2f} ms")

            assert response.status_code == expected_status, (
                f"Expected HTTP {expected_status}, "
                f"received {response.status_code}"
            )

            data = response.json()

            if validator:
                validator(data)

            assert response.headers.get("X-Request-ID")
            assert response.headers.get("X-Process-Time-Ms")

            passed += 1

            print("[PASS]")

        except Exception as exc:

            failures.append(name)

            print(f"[FAIL] {exc}")

    def validate_health(data):

        assert data["status"] == "healthy"

    def validate_readiness(data):

        assert data["status"] == "ready"

    def validate_answer(data):

        assert data["status"] == "answered"
        assert "12 months" in data["answer"].lower()

        assert any(
            citation["filename"] == "KYC_Policy.pdf"
            and citation["page_number"] == 5
            for citation in data["citations"]
        )

        print(f"Answer: {data['answer']}")
        print(f"Total tokens: {data['total_tokens']}")
        print(
            f"RAG latency: "
            f"{data['total_latency_ms']} ms"
        )

    def validate_search(data):

        assert data["result_count"] == 3

        assert all(
            result["filename"] == "Loan_Eligibility_Policy.pdf"
            for result in data["results"]
        )

        assert any(
            result["page_number"] == 4
            and "25000" in result["content"].replace(",", "")
            for result in data["results"]
        )

        print(f"Retrieved results: {data['result_count']}")

    def validate_abstention(data):

        assert data["status"] == "abstained"
        assert data["citations"] == []

        print(f"Answer: {data['answer']}")

    def validate_invalid_request(data):

        assert data["error"] == "validation_error"
        assert data["request_id"]

    def validate_unauthorized(data):

        assert data["error"] == "unauthorized"

    def validate_ingestion(data):

        assert data["status"] == "completed"
        assert data["documents"] == 8
        assert data["chunks"] == 48
        assert data["indexed_documents"] == 48
        assert data["embedding_dimensions"] == 1536

        print(f"Indexed chunks: {data['indexed_documents']}")
        print(f"Ingestion time: {data['elapsed_seconds']} seconds")

    print("\nLIVE BANKING RAG API INTEGRATION TEST")
    print("=" * 60)

    with httpx.Client(
    base_url=BASE_URL,
    timeout=120.0,
    headers={
        "X-API-Key": APP_API_KEY
    },
) as client:

        run_test(
            "Application health",
            "GET",
            "/health",
            200,
            validate_health,
        )

        run_test(
            "Azure dependency readiness",
            "GET",
            "/ready",
            200,
            validate_readiness,
        )

        run_test(
            "Grounded banking policy answer",
            "POST",
            "/api/v1/ask",
            200,
            validate_answer,
            json={
                "question": (
                    "How often should high-risk customers "
                    "undergo KYC review?"
                )
            },
        )

        run_test(
            "Filtered hybrid document search",
            "POST",
            "/api/v1/search",
            200,
            validate_search,
            json={
                "query": (
                    "Minimum monthly income for salaried "
                    "personal loan applicants"
                ),
                "mode": "hybrid",
                "top_k": 3,
                "filename": "Loan_Eligibility_Policy.pdf",
            },
        )

        run_test(
            "Out-of-scope question abstention",
            "POST",
            "/api/v1/ask",
            200,
            validate_abstention,
            json={
                "question": (
                    "Who was the first person "
                    "to walk on the Moon?"
                )
            },
        )

        run_test(
            "Invalid request validation",
            "POST",
            "/api/v1/ask",
            422,
            validate_invalid_request,
            json={
                "question": "",
                "top_k": 0,
            },
        )

        run_test(
            "Unauthorized document ingestion",
            "POST",
            "/api/v1/ingest",
            401,
            validate_unauthorized,
        )

        run_test(
            "Authorized document ingestion",
            "POST",
            "/api/v1/ingest",
            200,
            validate_ingestion,
            headers={
                "X-Admin-API-Key": ADMIN_API_KEY
            },
        )

    total_tests = passed + len(failures)

    print("\nLIVE API INTEGRATION TEST SUMMARY")
    print("=" * 60)
    print(f"Total tests: {total_tests}")
    print(f"Passed: {passed}")
    print(f"Failed: {len(failures)}")
    print(f"Pass rate: {passed / total_tests * 100:.2f}%")

    if failures:

        for failure in failures:
            print(f"[FAIL] {failure}")

        raise RuntimeError(
            "Live API integration tests failed."
        )

    print("=" * 60)
    print("ALL LIVE API INTEGRATION TESTS PASSED")


if __name__ == "__main__":
    main()
