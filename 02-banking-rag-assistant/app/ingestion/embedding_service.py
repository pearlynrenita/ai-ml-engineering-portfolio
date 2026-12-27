
"""Generate document and query embeddings using Azure OpenAI."""

import math
import os
from pathlib import Path

from dotenv import load_dotenv
from azure.identity import (
    DefaultAzureCredential,
    get_bearer_token_provider,
)
from openai import AzureOpenAI


# Load environment configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


class EmbeddingService:
    """Reusable Azure OpenAI embedding service."""

    def __init__(self):

        self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        self.api_version = os.getenv("AZURE_OPENAI_API_VERSION")
        self.deployment = os.getenv(
            "AZURE_OPENAI_EMBEDDING_DEPLOYMENT"
        )

        self.dimensions = int(
            os.getenv("EMBEDDING_DIMENSIONS", "1536")
        )

        self.batch_size = 16

        if not all([
            self.endpoint,
            self.api_version,
            self.deployment,
        ]):
            raise ValueError(
                "Azure OpenAI embedding configuration is missing."
            )

        # Passwordless Azure authentication
        self.credential = DefaultAzureCredential()

        token_provider = get_bearer_token_provider(
            self.credential,
            "https://cognitiveservices.azure.com/.default",
        )

        self.client = AzureOpenAI(
            azure_endpoint=self.endpoint,
            api_version=self.api_version,
            azure_ad_token_provider=token_provider,
            timeout=float(
                os.getenv("REQUEST_TIMEOUT_SECONDS", "30")
            ),
            max_retries=int(
                os.getenv("MAX_RETRIES", "3")
            ),
        )

    def validate_embedding(
        self,
        embedding: list[float],
    ) -> None:
        """Validate vector dimensions and numerical values."""

        if len(embedding) != self.dimensions:
            raise ValueError(
                f"Expected {self.dimensions} dimensions, "
                f"received {len(embedding)}."
            )

        if not all(math.isfinite(value) for value in embedding):
            raise ValueError(
                "Embedding contains invalid numerical values."
            )

        if not any(embedding):
            raise ValueError("Embedding is a zero vector.")

    def embed_texts(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """Generate embeddings in batches."""

        if not texts:
            return []

        if any(not text.strip() for text in texts):
            raise ValueError("Empty embedding input detected.")

        all_embeddings = []

        for start in range(0, len(texts), self.batch_size):

            batch = texts[start:start + self.batch_size]

            response = self.client.embeddings.create(
                model=self.deployment,
                input=batch,
                dimensions=self.dimensions,
            )

            # Preserve the original input order
            results = sorted(
                response.data,
                key=lambda item: item.index,
            )

            if [item.index for item in results] != list(
                range(len(batch))
            ):
                raise RuntimeError(
                    "Embedding response indexes do not match inputs."
                )

            for item in results:

                embedding = item.embedding

                self.validate_embedding(embedding)

                all_embeddings.append(embedding)

        return all_embeddings

    def embed_query(self, query: str) -> list[float]:
        """Generate an embedding for a user question."""

        return self.embed_texts([query])[0]

    def close(self):
        """Release client resources."""

        self.client.close()
        self.credential.close()


# Standalone verification
if __name__ == "__main__":

    import numpy as np

    service = EmbeddingService()

    try:

        texts = [
            "High-risk customers require annual KYC reviews.",
            "How often should high-risk customer KYC be updated?",
            "Employees must complete information security training.",
        ]

        embeddings = service.embed_texts(texts)

        print("\nAZURE OPENAI EMBEDDING GENERATION")
        print("=" * 60)

        for index, embedding in enumerate(
            embeddings,
            start=1,
        ):

            print(
                f"[PASS] Text {index}: "
                f"{len(embedding)} dimensions"
            )

        # Compare semantic similarity
        def cosine_similarity(a, b):

            a = np.asarray(a)
            b = np.asarray(b)

            return float(
                np.dot(a, b)
                / (np.linalg.norm(a) * np.linalg.norm(b))
            )

        related_score = cosine_similarity(
            embeddings[0],
            embeddings[1],
        )

        unrelated_score = cosine_similarity(
            embeddings[0],
            embeddings[2],
        )

        print("\nSEMANTIC SIMILARITY TEST")
        print("-" * 60)

        print(
            f"Related banking texts: {related_score:.4f}"
        )

        print(
            f"Unrelated banking texts: {unrelated_score:.4f}"
        )

        if related_score <= unrelated_score:
            raise RuntimeError(
                "Unexpected semantic similarity result."
            )

        print("=" * 60)
        print("EMBEDDING GENERATION COMPLETED SUCCESSFULLY")

    finally:

        service.close()
