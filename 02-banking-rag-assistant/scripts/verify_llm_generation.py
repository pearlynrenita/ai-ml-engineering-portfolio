
"""Verify grounded answer generation using banking policies."""

from app.retrieval.search_service import SearchService
from app.generation.context_builder import ContextBuilder
from app.generation.prompt_builder import PromptBuilder
from app.generation.llm_service import LLMService


def main():

    search_service = SearchService()
    llm_service = None

    try:

        llm_service = LLMService()

        question = (
            "How often should high-risk customers "
            "undergo KYC review?"
        )

        # Retrieve relevant banking policies
        results = search_service.search(
            query=question,
            mode="hybrid",
            top_k=5,
        )

        # Construct context and source mapping
        context_builder = ContextBuilder()
        context = context_builder.build(results)

        # Build system and user prompts
        prompt_builder = PromptBuilder()

        messages = prompt_builder.build_messages(
            question=question,
            context=context,
        )

        # Generate the grounded answer
        response = llm_service.generate(messages)

        print("\nAZURE OPENAI LLM GENERATION TEST")
        print("=" * 60)

        print(f"Question: {question}")

        print("\nGENERATED ANSWER")
        print("-" * 60)
        print(response.answer)

        print("\nSOURCE MAPPING")
        print("-" * 60)

        for source in context.sources:

            print(
                f"[{source.source_id}] "
                f"{source.filename} | "
                f"Page {source.page_number}"
            )

        print("\nLLM EXECUTION STATISTICS")
        print("-" * 60)

        print(f"Model: {response.model}")
        print(f"Prompt tokens: {response.prompt_tokens}")
        print(
            f"Completion tokens: "
            f"{response.completion_tokens}"
        )
        print(f"Total tokens: {response.total_tokens}")
        print(f"Finish reason: {response.finish_reason}")
        print(f"LLM latency: {response.latency_ms:.2f} ms")

        # Validate the expected policy answer
        assert "12 months" in response.answer.lower(), (
            "Expected KYC review frequency not found."
        )

        # Identify the expected source
        expected_source = next(
            source for source in context.sources
            if source.filename == "KYC_Policy.pdf"
            and source.page_number == 5
        )

        expected_citation = (
            f"[{expected_source.source_id}]"
        )

        assert expected_citation in response.answer, (
            "Expected source citation not found."
        )

        print("\n[PASS] Expected policy answer")
        print("[PASS] Expected source citation")
        print("[PASS] LLM response completed successfully")

        print("=" * 60)
        print("LLM GENERATION VERIFICATION PASSED")

    finally:

        search_service.close()

        if llm_service is not None:
            llm_service.close()


if __name__ == "__main__":
    main()
