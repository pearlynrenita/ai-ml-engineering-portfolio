
"""Construct token-budgeted context for grounded RAG generation."""

import os
from dataclasses import dataclass
from pathlib import Path

import tiktoken
from dotenv import load_dotenv

from app.retrieval.search_service import SearchResult


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass
class ContextSource:
    """Represent a source available for answer citations."""

    source_id: str
    chunk_id: str
    filename: str
    document_title: str
    page_number: int
    section_title: str
    source_url: str
    content: str
    score: float


@dataclass
class RAGContext:
    """Represent the context supplied to the language model."""

    text: str
    sources: list[ContextSource]
    token_count: int
    skipped_chunks: int


class ContextBuilder:
    """Build source-labelled context within a token budget."""

    def __init__(self):

        self.max_context_tokens = int(
            os.getenv("MAX_CONTEXT_TOKENS", "4000")
        )

        if self.max_context_tokens <= 0:
            raise ValueError("Invalid context token budget.")

        # Tokenizer for GPT-4.1-mini
        self.encoding = tiktoken.get_encoding("o200k_base")

    def count_tokens(self, text: str) -> int:
        """Calculate the number of context tokens."""

        return len(
            self.encoding.encode(
                text,
                disallowed_special=(),
            )
        )

    def build(
        self,
        results: list[SearchResult],
    ) -> RAGContext:
        """Convert retrieved chunks into labelled context."""

        context_blocks = []
        sources = []
        seen_chunks = set()
        skipped_chunks = 0

        for result in results:

            # Avoid duplicate chunks
            if result.chunk_id in seen_chunks:
                skipped_chunks += 1
                continue

            seen_chunks.add(result.chunk_id)

            source_id = f"S{len(sources) + 1}"

            block = (
                f"[{source_id}]\n"
                f"Document: {result.document_title}\n"
                f"Filename: {result.filename}\n"
                f"Page: {result.page_number}\n"
                f"Section: {result.section_title}\n"
                f"Content:\n{result.content}\n"
                f"[END {source_id}]"
            )

            candidate_context = "\n\n".join(
                context_blocks + [block]
            )

            # Preserve complete chunks within the token budget
            if (
                self.count_tokens(candidate_context)
                > self.max_context_tokens
            ):
                skipped_chunks += 1
                continue

            context_blocks.append(block)

            source = ContextSource(
                source_id=source_id,
                chunk_id=result.chunk_id,
                filename=result.filename,
                document_title=result.document_title,
                page_number=result.page_number,
                section_title=result.section_title,
                source_url=result.source_url,
                content=result.content,
                score=result.score,
            )

            sources.append(source)

        context_text = "\n\n".join(context_blocks)

        return RAGContext(
            text=context_text,
            sources=sources,
            token_count=self.count_tokens(context_text),
            skipped_chunks=skipped_chunks,
        )
