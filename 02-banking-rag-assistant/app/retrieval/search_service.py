
"""Retrieve relevant banking policy chunks from Azure AI Search."""

import os
import time
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery

from app.ingestion.embedding_service import EmbeddingService


# Load environment configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass
class SearchResult:
    """Represent a retrieved policy chunk."""

    chunk_id: str
    filename: str
    document_title: str
    source_url: str
    page_number: int
    section_title: str
    chunk_number: int
    content: str
    token_count: int
    score: float


class SearchService:
    """Support keyword, vector and hybrid retrieval."""

    def __init__(self):

        self.endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
        self.index_name = os.getenv("AZURE_SEARCH_INDEX_NAME")
        self.default_top_k = int(os.getenv("TOP_K", "5"))

        if not self.endpoint or not self.index_name:
            raise ValueError(
                "Azure AI Search configuration is missing."
            )

        self.credential = DefaultAzureCredential()

        self.client = SearchClient(
            endpoint=self.endpoint,
            index_name=self.index_name,
            credential=self.credential,
        )

        # Initialize embeddings only when required
        self.embedding_service = None

        # Retrieve metadata and content, not stored vectors
        self.select_fields = [
            "chunk_id",
            "filename",
            "document_title",
            "source_url",
            "page_number",
            "section_title",
            "chunk_number",
            "content",
            "token_count",
        ]

    def get_embedding_service(self):
        """Create the embedding service when needed."""

        if self.embedding_service is None:
            self.embedding_service = EmbeddingService()

        return self.embedding_service

    def search(
        self,
        query: str,
        mode: str = "hybrid",
        top_k: int | None = None,
        filename: str | None = None,
    ) -> list[SearchResult]:
        """Retrieve relevant chunks using the selected mode."""

        query = query.strip()
        mode = mode.lower().strip()

        if not query:
            raise ValueError("Search query cannot be empty.")

        if mode not in {"keyword", "vector", "hybrid"}:
            raise ValueError("Unsupported search mode.")

        if top_k is None:
            top_k = self.default_top_k

        if not 1 <= top_k <= 50:
            raise ValueError("Top K must be between 1 and 50.")

        search_options = {
            "top": top_k,
            "select": self.select_fields,
        }

        # Optional document-level filtering
        if filename:
            safe_filename = filename.replace("'", "''")

            search_options["filter"] = (
                f"filename eq '{safe_filename}'"
            )

        # Configure keyword retrieval
        if mode in {"keyword", "hybrid"}:

            search_options["search_text"] = query
            search_options["query_type"] = "simple"

        else:

            search_options["search_text"] = None

        # Configure vector retrieval
        if mode in {"vector", "hybrid"}:

            embedding_service = self.get_embedding_service()

            query_vector = embedding_service.embed_query(query)

            vector_query = VectorizedQuery(
                vector=query_vector,
                k_nearest_neighbors=50,
                fields="content_vector",
            )

            search_options["vector_queries"] = [
                vector_query
            ]

        # Execute Azure AI Search request
        response = self.client.search(**search_options)

        results = []

        for item in response:

            result = SearchResult(
                chunk_id=item["chunk_id"],
                filename=item["filename"],
                document_title=item["document_title"],
                source_url=item["source_url"],
                page_number=item["page_number"],
                section_title=item["section_title"],
                chunk_number=item["chunk_number"],
                content=item["content"],
                token_count=item["token_count"],
                score=float(item["@search.score"]),
            )

            results.append(result)

        return results

    def close(self):
        """Release Azure client resources."""

        self.client.close()

        if self.embedding_service is not None:
            self.embedding_service.close()

        self.credential.close()


# Standalone retrieval verification
if __name__ == "__main__":

    service = SearchService()

    try:

        question = (
            "How often should high-risk customers "
            "undergo KYC review?"
        )

        print("\nBANKING RAG RETRIEVAL TEST")
        print("=" * 60)
        print(f"Question: {question}")

        for mode in ["keyword", "vector", "hybrid"]:

            start_time = time.perf_counter()

            results = service.search(
                query=question,
                mode=mode,
                top_k=5,
            )

            elapsed_ms = (
                time.perf_counter() - start_time
            ) * 1000

            print(f"\nSEARCH MODE: {mode.upper()}")
            print("-" * 60)

            print(f"Results: {len(results)}")
            print(f"Latency: {elapsed_ms:.2f} ms")

            for rank, result in enumerate(
                results,
                start=1,
            ):

                print(
                    f"{rank}. {result.filename} | "
                    f"Page {result.page_number} | "
                    f"Score: {result.score:.4f}"
                )

                print(f"   Section: {result.section_title}")

            if not results:
                raise RuntimeError(
                    f"No results returned for {mode} search."
                )

            # Validate expected policy retrieval
            expected_found = any(
                result.filename == "KYC_Policy.pdf"
                and result.page_number == 5
                for result in results
            )

            if not expected_found:
                raise RuntimeError(
                    f"Expected KYC policy page was not "
                    f"retrieved by {mode} search."
                )

            print("[PASS] Expected policy page retrieved")

            if mode == "hybrid":

                print("\nTOP HYBRID SEARCH RESULT")
                print("-" * 60)
                print(results[0].content)

        # Test document-level metadata filtering
        filtered_results = service.search(
            query="Periodic KYC review",
            mode="keyword",
            top_k=3,
            filename="KYC_Policy.pdf",
        )

        if not filtered_results or any(
            result.filename != "KYC_Policy.pdf"
            for result in filtered_results
        ):
            raise RuntimeError("Filename filtering failed.")

        print("\n[PASS] Document metadata filtering")
        print("=" * 60)
        print("ALL RETRIEVAL TESTS PASSED")

    finally:

        service.close()
