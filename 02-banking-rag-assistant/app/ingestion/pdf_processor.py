
"""Extract and preprocess banking policy PDF documents."""

import re
from dataclasses import dataclass

import pymupdf

from app.ingestion.blob_loader import (
    BankingDocument,
    BlobDocumentLoader,
)


@dataclass
class DocumentPage:
    """Represent an extracted and cleaned PDF page."""

    filename: str
    document_title: str
    source_url: str
    page_number: int
    text: str


def clean_text(text: str) -> str:
    """Remove known headers, footers and unwanted whitespace."""

    cleaned_lines = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        # Remove repeated document header
        if line == (
            "Horizon Banking Corporation | "
            "Synthetic Banking Knowledge Base"
        ):
            continue

        # Remove repeated disclaimer footer
        if line == (
            "FICTIONAL DOCUMENT - FOR AI ENGINEERING "
            "DEMONSTRATION ONLY"
        ):
            continue

        # Remove printed page numbers
        if re.fullmatch(r"Page\s+\d+", line):
            continue

        # Normalize spaces without changing policy content
        line = re.sub(r"[ \t]+", " ", line)

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines).strip()


class PDFProcessor:
    """Extract page-level text and metadata from PDFs."""

    def extract_pages(
        self,
        document: BankingDocument,
    ) -> list[DocumentPage]:

        pages = []

        # Open PDF directly from downloaded bytes
        with pymupdf.open(
            stream=document.content,
            filetype="pdf",
        ) as pdf:

            metadata = pdf.metadata or {}

            document_title = (
                metadata.get("title")
                or document.filename
            )

            for page_index, page in enumerate(pdf):

                page_number = page_index + 1

                # Skip the cover page of our synthetic PDFs
                if page_number == 1:
                    continue

                raw_text = page.get_text("text")

                cleaned_text = clean_text(raw_text)

                if not cleaned_text:
                    continue

                pages.append(
                    DocumentPage(
                        filename=document.filename,
                        document_title=document_title,
                        source_url=document.source_url,
                        page_number=page_number,
                        text=cleaned_text,
                    )
                )

        return pages

    def process_documents(
        self,
        documents: list[BankingDocument],
    ) -> list[DocumentPage]:
        """Process all downloaded PDF documents."""

        all_pages = []

        for document in documents:

            pages = self.extract_pages(document)

            if not pages:
                raise ValueError(
                    f"No extractable pages: {document.filename}"
                )

            all_pages.extend(pages)

        return all_pages


# Standalone verification
if __name__ == "__main__":

    loader = BlobDocumentLoader()

    try:

        documents = loader.load_documents()

        processor = PDFProcessor()

        pages = processor.process_documents(documents)

        print("\nPDF EXTRACTION AND PREPROCESSING")
        print("=" * 60)

        for document in documents:

            document_pages = [
                page for page in pages
                if page.filename == document.filename
            ]

            print(
                f"[PROCESSED] {document.filename}: "
                f"{len(document_pages)} content pages"
            )

        print("=" * 60)
        print(f"Total documents: {len(documents)}")
        print(f"Total extracted pages: {len(pages)}")

        total_characters = sum(
            len(page.text) for page in pages
        )

        print(f"Total characters: {total_characters:,}")

        # Display one extracted page
        if pages:

            sample = pages[0]

            print("\nSAMPLE EXTRACTED PAGE")
            print("-" * 60)
            print(f"Document: {sample.document_title}")
            print(f"Page number: {sample.page_number}")
            print("-" * 60)
            print(sample.text)

        if len(documents) != 8 or len(pages) != 48:
            raise RuntimeError(
                "Unexpected document or page count."
            )

        print("\nPDF PROCESSING COMPLETED SUCCESSFULLY")

    finally:

        loader.close()
