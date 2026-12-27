
"""Verify RAG context and prompt construction."""

from app.retrieval.search_service import SearchService
from app.generation.context_builder import ContextBuilder
from app.generation.prompt_builder import PromptBuilder


def main():

    search_service = SearchService()

    try:

        question = (
            "How often should high-risk customers "
            "undergo KYC review?"
        )

        results = search_service.search(
            query=question,
            mode="hybrid",
            top_k=5,
        )

        context_builder = ContextBuilder()
        context = context_builder.build(results)

        prompt_builder = PromptBuilder()

        messages = prompt_builder.build_messages(
            question=question,
            context=context,
        )

        print("\nRAG CONTEXT AND PROMPT VERIFICATION")
        print("=" * 60)

        print(f"Question: {question}")
        print(f"Retrieved chunks: {len(results)}")
        print(f"Context sources: {len(context.sources)}")
        print(f"Context tokens: {context.token_count}")
        print(
            f"Maximum context tokens: "
            f"{context_builder.max_context_tokens}"
        )
        print(f"Skipped chunks: {context.skipped_chunks}")

        print("\nSOURCE MAPPING")
        print("-" * 60)

        for source in context.sources:

            print(
                f"[{source.source_id}] "
                f"{source.filename} | "
                f"Page {source.page_number}"
            )

        print("\nFIRST CONTEXT SOURCE")
        print("-" * 60)

        print(context.sources[0].content)

        print("\nPROMPT STATISTICS")
        print("-" * 60)

        print(f"Messages: {len(messages)}")

        print(
            "System prompt tokens:",
            context_builder.count_tokens(
                messages[0]["content"]
            ),
        )

        print(
            "User prompt tokens:",
            context_builder.count_tokens(
                messages[1]["content"]
            ),
        )

        # Validate context and prompt construction
        assert context.sources

        assert (
            context.token_count
            <= context_builder.max_context_tokens
        )

        assert any(
            source.filename == "KYC_Policy.pdf"
            and source.page_number == 5
            for source in context.sources
        )

        assert messages[0]["role"] == "system"
        assert messages[1]["role"] == "user"

        assert "[S1]" in messages[1]["content"]
        assert question in messages[1]["content"]

        print("=" * 60)
        print("CONTEXT AND PROMPT VERIFICATION PASSED")

    finally:

        search_service.close()


if __name__ == "__main__":
    main()
