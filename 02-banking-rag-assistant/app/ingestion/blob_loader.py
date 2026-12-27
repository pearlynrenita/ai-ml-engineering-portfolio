
"""Load banking PDF documents from Azure Blob Storage."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient


# Load environment configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass
class BankingDocument:
    """Represent a downloaded banking document."""

    filename: str
    source_url: str
    content: bytes
    size_bytes: int


class BlobDocumentLoader:
    """Load PDF documents using passwordless authentication."""

    def __init__(self):

        account_url = os.getenv("AZURE_STORAGE_ACCOUNT_URL")
        container_name = os.getenv("AZURE_STORAGE_CONTAINER_NAME")

        if not account_url or not container_name:
            raise ValueError("Azure Storage configuration is missing.")

        self.credential = DefaultAzureCredential()

        self.blob_service = BlobServiceClient(
            account_url=account_url,
            credential=self.credential,
        )

        self.container = self.blob_service.get_container_client(
            container_name
        )

    def load_documents(self) -> list[BankingDocument]:
        """Download all PDF documents from the container."""

        documents = []

        for blob in self.container.list_blobs():

            # Ignore non-PDF files
            if not blob.name.lower().endswith(".pdf"):
                continue

            blob_client = self.container.get_blob_client(blob.name)

            # Download PDF content into memory
            content = blob_client.download_blob().readall()

            if not content:
                raise ValueError(f"Empty document: {blob.name}")

            document = BankingDocument(
                filename=blob.name,
                source_url=blob_client.url,
                content=content,
                size_bytes=len(content),
            )

            documents.append(document)

        return sorted(documents, key=lambda doc: doc.filename)

    def close(self):
        """Release Azure client resources."""

        self.blob_service.close()
        self.credential.close()


# Standalone execution for verification
if __name__ == "__main__":

    loader = BlobDocumentLoader()

    try:
        documents = loader.load_documents()

        print("\nAZURE BLOB DOCUMENT LOADING")
        print("=" * 60)

        for document in documents:
            print(
                f"[LOADED] {document.filename} "
                f"({document.size_bytes:,} bytes)"
            )

        print("=" * 60)
        print(f"Total documents loaded: {len(documents)}")

        if len(documents) != 8:
            raise RuntimeError("Expected 8 banking documents.")

        print("ALL BANKING DOCUMENTS LOADED SUCCESSFULLY")

    finally:
        loader.close()
