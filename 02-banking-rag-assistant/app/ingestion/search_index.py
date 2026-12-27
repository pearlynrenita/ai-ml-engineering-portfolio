
"""Create and manage the Azure AI Search vector index."""

import os
from pathlib import Path

from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchField,
    SearchFieldDataType,
    SimpleField,
    SearchableField,
    VectorSearch,
    HnswAlgorithmConfiguration,
    HnswParameters,
    VectorSearchAlgorithmMetric,
    VectorSearchProfile,
)


# Load environment configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


class SearchIndexManager:
    """Manage the banking policy search index."""

    def __init__(self):

        self.endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
        self.index_name = os.getenv("AZURE_SEARCH_INDEX_NAME")

        self.dimensions = int(
            os.getenv("EMBEDDING_DIMENSIONS", "1536")
        )

        if not self.endpoint or not self.index_name:
            raise ValueError(
                "Azure AI Search configuration is missing."
            )

        # Passwordless authentication
        self.credential = DefaultAzureCredential()

        self.client = SearchIndexClient(
            endpoint=self.endpoint,
            credential=self.credential,
        )

    def build_index(self) -> SearchIndex:
        """Define searchable fields and vector configuration."""

        fields = [

            SimpleField(
                name="chunk_id",
                type=SearchFieldDataType.String,
                key=True,
                filterable=True,
            ),

            SearchableField(
                name="filename",
                type=SearchFieldDataType.String,
                filterable=True,
            ),

            SearchableField(
                name="document_title",
                type=SearchFieldDataType.String,
                filterable=True,
            ),

            SimpleField(
                name="source_url",
                type=SearchFieldDataType.String,
            ),

            SimpleField(
                name="page_number",
                type=SearchFieldDataType.Int32,
                filterable=True,
                sortable=True,
            ),

            SearchableField(
                name="section_title",
                type=SearchFieldDataType.String,
                filterable=True,
            ),

            SimpleField(
                name="chunk_number",
                type=SearchFieldDataType.Int32,
                filterable=True,
                sortable=True,
            ),

            SearchableField(
                name="content",
                type=SearchFieldDataType.String,
                analyzer_name="en.lucene",
            ),

            SimpleField(
                name="token_count",
                type=SearchFieldDataType.Int32,
                filterable=True,
                sortable=True,
            ),

            SearchField(
                name="content_vector",
                type=SearchFieldDataType.Collection(
                    SearchFieldDataType.Single
                ),
                searchable=True,
                vector_search_dimensions=self.dimensions,
                vector_search_profile_name=(
                    "banking-vector-profile"
                ),
            ),
        ]

        # Configure approximate nearest-neighbor search
        vector_search = VectorSearch(

            algorithms=[
                HnswAlgorithmConfiguration(
                    name="banking-hnsw",
                    parameters=HnswParameters(
                        m=4,
                        ef_construction=400,
                        ef_search=500,
                        metric=VectorSearchAlgorithmMetric.COSINE,
                    ),
                )
            ],

            profiles=[
                VectorSearchProfile(
                    name="banking-vector-profile",
                    algorithm_configuration_name="banking-hnsw",
                )
            ],
        )

        return SearchIndex(
            name=self.index_name,
            fields=fields,
            vector_search=vector_search,
        )

    def create_or_update_index(self) -> SearchIndex:
        """Create the index or apply compatible schema updates."""

        index = self.build_index()

        return self.client.create_or_update_index(index)

    def close(self):
        """Release Azure client resources."""

        self.client.close()
        self.credential.close()


# Standalone execution
if __name__ == "__main__":

    manager = SearchIndexManager()

    try:

        index = manager.create_or_update_index()

        print("\nAZURE AI SEARCH INDEX CREATION")
        print("=" * 60)

        print(f"Index name: {index.name}")
        print(f"Total fields: {len(index.fields)}")

        print("\nINDEX FIELDS")
        print("-" * 60)

        for field in index.fields:

            print(f"[FIELD] {field.name}: {field.type}")

        vector_field = next(
            field for field in index.fields
            if field.name == "content_vector"
        )

        print("\nVECTOR CONFIGURATION")
        print("-" * 60)

        print(
            "Dimensions:",
            vector_field.vector_search_dimensions,
        )

        print(
            "Vector profile:",
            vector_field.vector_search_profile_name,
        )

        print(
            "Algorithm:",
            index.vector_search.algorithms[0].kind,
        )

        if len(index.fields) != 10:
            raise RuntimeError("Unexpected index field count.")

        if (
            vector_field.vector_search_dimensions
            != manager.dimensions
        ):
            raise RuntimeError("Vector dimensions mismatch.")

        print("=" * 60)
        print("SEARCH INDEX CREATED SUCCESSFULLY")

    finally:

        manager.close()
