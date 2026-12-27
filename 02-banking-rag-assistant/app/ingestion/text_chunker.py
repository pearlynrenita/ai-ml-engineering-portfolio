
"""Split banking policy text into token-aware searchable chunks."""

import hashlib
import os
import re
from dataclasses import dataclass
from pathlib import Path

import tiktoken
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.ingestion.blob_loader import BlobDocumentLoader
from app.ingestion.pdf_processor import DocumentPage, PDFProcessor


# Load configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass
class DocumentChunk:
    """Represent a searchable document chunk."""

    chunk_id: str
    filename: str
    document_title: str
    source_url: str
    page_number: int
    section_title: str
    chunk_number: int
    content: str
    token_count: int


class TextChunker:
    """Create token-aware chunks with citation metadata."""

    def __init__(self):

        self.chunk_size = int(os.getenv("CHUNK_SIZE", "500"))
        self.chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "100"))

        if not 0 <= self.chunk_overlap < self.chunk_size:
            raise ValueError("Invalid chunk size or overlap.")

        # Tokenizer compatible with our embedding model
        self.encoding = tiktoken.get_encoding("cl100k_base")

        # Recursive splitting preserves natural text boundaries
        self.splitter = (
            RecursiveCharacterTextSplitter.from_tiktoken_encoder(
                encoding_name="cl100k_base",
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap,
                separators=["\n\n", "\n", ". ", " ", ""],
            )
        )

    def count_tokens(self, text: str) -> int:
        """Calculate the number of tokens in a text."""

        return len(self.encoding.encode(text))

    @staticmethod
    def get_section_title(text: str) -> str:
        """Extract the numbered section heading."""

        first_line = text.splitlines()[0].strip()

        if re.match(r"^\d+\.\s+", first_line):
            return first_line

        return "General"

    @staticmethod
    def generate_chunk_id(
        filename: str,
        page_number: int,
        chunk_number: int,
    ) -> str:
        """Generate a stable and unique chunk identifier."""

        identifier = (
            f"{filename}|{page_number}|{chunk_number}"
        )

        return hashlib.sha256(
            identifier.encode("utf-8")
        ).hexdigest()

    def chunk_page(
        self,
        page: DocumentPage,
    ) -> list[DocumentChunk]:
        """Split one PDF page into searchable chunks."""

        chunks = []

        section_title = self.get_section_title(page.text)

        text_parts = self.splitter.split_text(page.text)

        for chunk_number, text in enumerate(
            text_parts,
            start=1,
        ):

            text = text.strip()

            if not text:
                continue

            token_count = self.count_tokens(text)

            if token_count > self.chunk_size:
                raise ValueError(
                    f"Chunk exceeds token limit: {token_count}"
                )

            chunk = DocumentChunk(
                chunk_id=self.generate_chunk_id(
                    page.filename,
                    page.page_number,
                    chunk_number,
                ),
                filename=page.filename,
                document_title=page.document_title,
                source_url=page.source_url,
                page_number=page.page_number,
                section_title=section_title,
                chunk_number=chunk_number,
                content=text,
                token_count=token_count,
            )

            chunks.append(chunk)

        return chunks

    def chunk_pages(
        self,
        pages: list[DocumentPage],
    ) -> list[DocumentChunk]:
        """Create chunks from all extracted PDF pages."""

        all_chunks = []

        for page in pages:
            all_chunks.extend(self.chunk_page(page))

        return all_chunks


# Standalone verification
if __name__ == "__main__":

    loader = BlobDocumentLoader()

    try:

        documents = loader.load_documents()

        processor = PDFProcessor()
        pages = processor.process_documents(documents)

        chunker = TextChunker()
        chunks = chunker.chunk_pages(pages)

        if not chunks:
            raise RuntimeError("No chunks generated.")

        token_counts = [
            chunk.token_count for chunk in chunks
        ]

        print("\nDOCUMENT CHUNKING AND METADATA")
        print("=" * 60)

        for document in documents:

            document_chunks = [
                chunk for chunk in chunks
                if chunk.filename == document.filename
            ]

            print(
                f"[CHUNKED] {document.filename}: "
                f"{len(document_chunks)} chunks"
            )

        print("=" * 60)
        print(f"Total documents: {len(documents)}")
        print(f"Total content pages: {len(pages)}")
        print(f"Total chunks: {len(chunks)}")
        print(f"Total tokens: {sum(token_counts):,}")
        print(f"Minimum chunk tokens: {min(token_counts)}")
        print(f"Maximum chunk tokens: {max(token_counts)}")
        print(
            f"Average chunk tokens: "
            f"{sum(token_counts) / len(chunks):.2f}"
        )

        # Validate chunk ID uniqueness
        chunk_ids = {
            chunk.chunk_id for chunk in chunks
        }

        if len(chunk_ids) != len(chunks):
            raise RuntimeError("Duplicate chunk IDs detected.")

        # Display sample chunk and metadata
        sample = chunks[0]

        print("\nSAMPLE DOCUMENT CHUNK")
        print("-" * 60)
        print(f"Chunk ID: {sample.chunk_id}")
        print(f"Filename: {sample.filename}")
        print(f"Title: {sample.document_title}")
        print(f"Page: {sample.page_number}")
        print(f"Section: {sample.section_title}")
        print(f"Chunk number: {sample.chunk_number}")
        print(f"Token count: {sample.token_count}")
        print(f"Source URL: {sample.source_url}")
        print("-" * 60)
        print(sample.content)

        print("\nDOCUMENT CHUNKING COMPLETED SUCCESSFULLY")

    finally:

        loader.close()
