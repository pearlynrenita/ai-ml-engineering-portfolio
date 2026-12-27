
"""Verify the complete banking RAG pipeline."""

from app.generation.rag_service import RAGService
from app.generation.prompt_builder import ABSTENTION_MESSAGE


def main():

    service = RAGService()

    test_cases = [
        {
            "name": "KYC policy question",
            "question": (
                "How often should high-risk customers "
                "undergo KYC review?"
            ),
            "expected_status": "answered",
            "expected_text": "12 months",
            "expected_source": "KYC_Policy.pdf",
            "expected_page": 5,
        },
        {
            "name": "Loan eligibility question",
            "question": (
                "What is the minimum monthly net income "
                "required for salaried personal loan applicants?"
            ),
            "expected_status": "answered",
            "expected_text": "25000",
            "expected_source": "Loan_Eligibility_Policy.pdf",
            "expected_page": 4,
        },
        {
            "name": "Out-of-scope question",
            "question": (
                "Who was the first person to walk on the Moon?"
            ),
            "expected_status": "abstained",
        },
        {
            "name": "No matching document",
            "question": "What is the KYC review frequency?",
            "filename": "Nonexistent_Policy.pdf",
            "expected_status": "abstained",
        },
    ]

    passed = 0
    failures = []

    try:

        print("\nCOMPLETE BANKING RAG PIPELINE TEST")
        print("=" * 60)

        for index, test in enumerate(test_cases, start=1):

            print(f"\nTEST {index}: {test['name']}")
            print("-" * 60)

            try:

                response = service.ask(
                    question=test["question"],
                    filename=test.get("filename"),
                )

                print(f"Question: {response.question}")
                print(f"Answer: {response.answer}")
                print(f"Status: {response.status}")

                print("\nCitations:")

                for citation in response.citations:

                    print(
                        f"[{citation.source_id}] "
                        f"{citation.filename} | "
                        f"Page {citation.page_number}"
                    )

                print("\nExecution statistics:")
                print(
                    f"Retrieved chunks: "
                    f"{response.retrieved_chunks}"
                )
                print(
                    f"Context tokens: "
                    f"{response.context_tokens}"
                )
                print(
                    f"LLM total tokens: "
                    f"{response.total_tokens}"
                )
                print(
                    f"Retrieval latency: "
                    f"{response.retrieval_latency_ms:.2f} ms"
                )
                print(
                    f"LLM latency: "
                    f"{response.llm_latency_ms:.2f} ms"
                )
                print(
                    f"Total latency: "
                    f"{response.total_latency_ms:.2f} ms"
                )
                print(
                    f"Validation: "
                    f"{response.validation_message}"
                )

                # Validate expected response status
                assert (
                    response.status == test["expected_status"]
                ), "Unexpected response status."

                if response.status == "answered":

                    # Normalize comma-separated financial amounts
                    normalized_answer = (
                        response.answer.lower().replace(",", "")
                    )

                    assert (
                        test["expected_text"].lower()
                        in normalized_answer
                    ), "Expected answer not found."

                    assert any(
                        citation.filename == test["expected_source"]
                        and citation.page_number == test["expected_page"]
                        for citation in response.citations
                    ), "Expected source citation not found."

                else:

                    assert response.answer == ABSTENTION_MESSAGE
                    assert not response.citations

                if test["name"] == "No matching document":

                    assert response.retrieved_chunks == 0
                    assert response.total_tokens == 0
                    assert response.llm_latency_ms == 0

                passed += 1

                print("\n[PASS]")

            except Exception as exc:

                failures.append(
                    f"{test['name']}: {exc}"
                )

                print(f"\n[FAIL] {exc}")

        # Verify citation rejection without additional API calls
        print("\nTEST 5: Invalid source citation")
        print("-" * 60)

        validation = service.citation_validator.validate(
            answer="The policy requires annual review [S99].",
            sources=[],
        )

        if (
            not validation.is_valid
            and validation.invalid_source_ids == ["S99"]
        ):

            passed += 1
            print("[PASS] Unknown citation rejected.")

        else:

            failures.append("Invalid citation was not rejected.")
            print("[FAIL] Invalid citation was not rejected.")

        total_tests = len(test_cases) + 1

        print("\nRAG PIPELINE TEST SUMMARY")
        print("=" * 60)
        print(f"Total tests: {total_tests}")
        print(f"Passed: {passed}")
        print(f"Failed: {total_tests - passed}")
        print(
            f"Pass rate: "
            f"{passed / total_tests * 100:.2f}%"
        )

        if failures:

            for failure in failures:
                print(f"[FAIL] {failure}")

            raise RuntimeError(
                "One or more RAG pipeline tests failed."
            )

        print("=" * 60)
        print("ALL RAG PIPELINE TESTS PASSED")

    finally:

        service.close()


if __name__ == "__main__":
    main()
