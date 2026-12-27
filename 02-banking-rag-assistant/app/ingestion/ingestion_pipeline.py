
"""End-to-end banking document ingestion and vector indexing."""

import os
import time
from dataclasses import asdict
from pathlib import Path

from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient

from app.ingestion.blob_loader import BlobDocumentLoader
from app.ingestion.pdf_processor import PDFProcessor
from app.ingestion.text_chunker import TextChunker
from app.ingestion.embedding_service import EmbeddingService


# Load environment configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


class IngestionPipeline:
    """Orchestrate document processing and vector indexing."""

    def __init__(self):

        self.endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
        self.index_name = os.getenv("AZURE_SEARCH_INDEX_NAME")

        if not self.endpoint or not self.index_name:
            raise ValueError(
                "Azure AI Search configuration is missing."
            )

        self.batch_size = 16

    def upload_documents(
        self,
        client: SearchClient,
        documents: list[dict],
    ) -> int:
        """Upload indexed documents and validate each result."""

        successful_count = 0

        for start in range(0, len(documents), self.batch_size):

            batch = documents[start:start + self.batch_size]

            results = client.upload_documents(
                documents=batch
            )

            if len(results) != len(batch):
                raise RuntimeError(
                    "Unexpected indexing response count."
                )

            failures = [
                result for result in results
                if not result.succeeded
            ]

            if failures:

                for failure in failures:
                    print(
                        f"[FAIL] {failure.key}: "
                        f"{failure.error_message}"
                    )

                raise RuntimeError(
                    f"{len(failures)} documents failed indexing."
                )

            successful_count += len(results)

            print(
                f"[INDEXED] {successful_count}/{len(documents)}"
            )

        return successful_count

    def run(self) -> dict:
        """Execute the complete ingestion pipeline."""

        start_time = time.perf_counter()

        print("\nBANKING RAG INGESTION PIPELINE")
        print("=" * 60)

        # Step 1: Download PDFs from Azure Blob Storage
        loader = BlobDocumentLoader()

        try:
            documents = loader.load_documents()
        finally:
            loader.close()

        if not documents:
            raise RuntimeError("No PDF documents found.")

        print(
            f"[1/5] Documents loaded: {len(documents)}"
        )

        # Step 2: Extract and preprocess PDF text
        processor = PDFProcessor()

        pages = processor.process_documents(documents)

        print(
            f"[2/5] Content pages extracted: {len(pages)}"
        )

        # Step 3: Generate searchable chunks
        chunker = TextChunker()

        chunks = chunker.chunk_pages(pages)

        if not chunks:
            raise RuntimeError("No document chunks generated.")

        chunk_ids = {
            chunk.chunk_id for chunk in chunks
        }

        if len(chunk_ids) != len(chunks):
            raise RuntimeError("Duplicate chunk IDs detected.")

        token_counts = [
            chunk.token_count for chunk in chunks
        ]

        print(
            f"[3/5] Document chunks generated: {len(chunks)}"
        )

        # Step 4: Generate embeddings in batches
        embedding_service = EmbeddingService()

        try:

            embeddings = embedding_service.embed_texts(
                [chunk.content for chunk in chunks]
            )

            dimensions = embedding_service.dimensions

        finally:

            embedding_service.close()

        if len(embeddings) != len(chunks):
            raise RuntimeError(
                "Embedding and chunk counts do not match."
            )

        print(
            f"[4/5] Embeddings generated: {len(embeddings)}"
        )

        # Step 5: Prepare Azure AI Search documents
        search_documents = []

        for chunk, embedding in zip(chunks, embeddings):

            search_document = asdict(chunk)

            search_document["content_vector"] = embedding

            search_documents.append(search_document)

        print("[5/5] Uploading documents to Azure AI Search")

        credential = DefaultAzureCredential()

        try:

            with SearchClient(
                endpoint=self.endpoint,
                index_name=self.index_name,
                credential=credential,
            ) as client:

                indexed_count = self.upload_documents(
                    client,
                    search_documents,
                )

        finally:

            credential.close()

        elapsed_seconds = time.perf_counter() - start_time

        # Return ingestion statistics
        summary = {
            "documents": len(documents),
            "content_pages": len(pages),
            "chunks": len(chunks),
            "total_tokens": sum(token_counts),
            "minimum_chunk_tokens": min(token_counts),
            "maximum_chunk_tokens": max(token_counts),
            "average_chunk_tokens": round(
                sum(token_counts) / len(token_counts), 2
            ),
            "embeddings": len(embeddings),
            "embedding_dimensions": dimensions,
            "indexed_documents": indexed_count,
            "elapsed_seconds": round(elapsed_seconds, 2),
        }

        return summary


# Standalone execution
if __name__ == "__main__":

    pipeline = IngestionPipeline()

    summary = pipeline.run()

    print("\nINGESTION SUMMARY")
    print("=" * 60)

    for key, value in summary.items():

        label = key.replace("_", " ").title()

        print(f"{label}: {value}")

    if summary["indexed_documents"] != summary["chunks"]:
        raise RuntimeError("Indexing count mismatch.")

    print("=" * 60)
    print("BANKING RAG INGESTION COMPLETED SUCCESSFULLY")
