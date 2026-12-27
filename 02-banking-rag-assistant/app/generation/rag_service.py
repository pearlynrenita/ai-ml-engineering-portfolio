
"""Orchestrate retrieval, generation and citation validation."""

import time
from dataclasses import dataclass, field

from app.retrieval.search_service import SearchService
from app.generation.context_builder import ContextBuilder
from app.generation.prompt_builder import (
    PromptBuilder,
    ABSTENTION_MESSAGE,
    CLARIFICATION_MESSAGE,
)
from app.generation.llm_service import LLMService
from app.guardrails.citation_validator import CitationValidator
from app.guardrails.input_guardrail import InputGuardrail
from app.guardrails.output_guardrail import OutputGuardrail


@dataclass
class Citation:
    """Represent a source citation returned to the user."""

    source_id: str
    chunk_id: str
    filename: str
    document_title: str
    page_number: int
    section_title: str
    source_url: str


@dataclass
class RAGResponse:
    """Represent the complete RAG application response."""

    question: str
    answer: str
    status: str
    search_mode: str
    citations: list[Citation] = field(default_factory=list)

    retrieved_chunks: int = 0
    context_sources: int = 0
    context_tokens: int = 0

    model: str | None = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

    retrieval_latency_ms: float = 0.0
    llm_latency_ms: float = 0.0
    total_latency_ms: float = 0.0

    validation_message: str = ""


class RAGService:
    """Provide end-to-end grounded banking question answering."""

    def __init__(self):

        self.search_service = SearchService()
        self.context_builder = ContextBuilder()
        self.prompt_builder = PromptBuilder()
        self.llm_service = LLMService()
        self.citation_validator = CitationValidator()
        self.input_guardrail = InputGuardrail()
        self.output_guardrail = OutputGuardrail()

    @staticmethod
    def elapsed_ms(start_time: float) -> float:
        """Calculate elapsed time in milliseconds."""

        return round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

    def ask(
        self,
        question: str,
        mode: str = "hybrid",
        top_k: int | None = None,
        filename: str | None = None,
    ) -> RAGResponse:
        """Execute the complete RAG workflow."""

        question = question.strip()

        if not question:
            raise ValueError("Question cannot be empty.")

        mode = mode.lower().strip()

        start_time = time.perf_counter()

        # Step 1: Validate input before making Azure calls
        input_validation = self.input_guardrail.validate(
            question
        )

        if not input_validation.is_allowed:

            return RAGResponse(
                question=question,
                answer=(
                    "I cannot process this request. "
                    "Please ask a question about the available "
                    "banking policies or operational procedures."
                ),
                status="blocked",
                search_mode=mode,
                validation_message=input_validation.reason,
                total_latency_ms=self.elapsed_ms(start_time),
            )

        # Step 2: Retrieve relevant banking policy chunks
        retrieval_start = time.perf_counter()

        results = self.search_service.search(
            query=question,
            mode=mode,
            top_k=top_k,
            filename=filename,
        )

        retrieval_latency = self.elapsed_ms(
            retrieval_start
        )

        # Step 3: Construct token-budgeted context
        context = self.context_builder.build(results)

        response = RAGResponse(
            question=question,
            answer=ABSTENTION_MESSAGE,
            status="abstained",
            search_mode=mode,
            retrieved_chunks=len(results),
            context_sources=len(context.sources),
            context_tokens=context.token_count,
            retrieval_latency_ms=retrieval_latency,
        )

        # Do not call the LLM without usable context
        if not context.sources:

            response.validation_message = (
                "No usable context available."
            )

            response.total_latency_ms = self.elapsed_ms(
                start_time
            )

            return response

        # Step 4: Construct grounded prompts
        messages = self.prompt_builder.build_messages(
            question=question,
            context=context,
        )

        # Step 5: Generate an answer
        generated = self.llm_service.generate(messages)

        # Capture model usage and performance metrics
        response.model = generated.model
        response.prompt_tokens = generated.prompt_tokens
        response.completion_tokens = generated.completion_tokens
        response.total_tokens = generated.total_tokens
        response.llm_latency_ms = generated.latency_ms

        # Step 6: Validate generated output
        output_validation = self.output_guardrail.validate(
            generated.answer
        )

        if not output_validation.is_allowed:

            response.answer = (
                "The generated response could not be safely returned. "
                "Please rephrase your banking policy question."
            )

            response.status = "blocked"
            response.citations = []
            response.validation_message = output_validation.reason

            response.total_latency_ms = self.elapsed_ms(
                start_time
            )

            return response

        # Step 7: Handle clarification without citations
        if generated.answer.strip() == CLARIFICATION_MESSAGE:

            response.answer = CLARIFICATION_MESSAGE
            response.status = "clarification_required"
            response.citations = []

            response.validation_message = (
                "Question requires clarification."
            )

            response.total_latency_ms = self.elapsed_ms(
                start_time
            )

            return response

        # Step 8: Handle model abstention
        if generated.answer.strip() == ABSTENTION_MESSAGE:

            response.validation_message = (
                "Model reported insufficient information."
            )

        else:

            # Step 9: Validate generated source identifiers
            validation = self.citation_validator.validate(
                answer=generated.answer,
                sources=context.sources,
            )

            response.validation_message = validation.reason

            if validation.is_valid:

                response.answer = generated.answer
                response.status = "answered"

                response.citations = [
                    Citation(
                        source_id=source.source_id,
                        chunk_id=source.chunk_id,
                        filename=source.filename,
                        document_title=source.document_title,
                        page_number=source.page_number,
                        section_title=source.section_title,
                        source_url=source.source_url,
                    )
                    for source in validation.citations
                ]

            else:

                # Fail closed when citations are invalid
                response.answer = ABSTENTION_MESSAGE
                response.status = "abstained"

        # Step 10: Capture total processing time
        response.total_latency_ms = self.elapsed_ms(
            start_time
        )

        return response

    def close(self):
        """Release Azure service resources."""

        try:
            self.search_service.close()
        finally:
            self.llm_service.close()
