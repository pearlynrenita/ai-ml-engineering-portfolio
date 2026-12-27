
"""Verify Azure service connectivity using passwordless authentication."""

import os
from pathlib import Path

from dotenv import load_dotenv
from azure.identity import (
    AzureCliCredential,
    get_bearer_token_provider,
)
from azure.storage.blob import BlobServiceClient
from azure.search.documents.indexes import SearchIndexClient
from openai import AzureOpenAI

# Load project configuration
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

# Use the signed-in Azure CLI user for local development
credential = AzureCliCredential()

failures = []


def run_test(name, test):
    """Execute a test and capture failures."""
    try:
        result = test()
        print(f"[PASS] {name}: {result}")
    except Exception as error:
        failures.append(name)
        print(f"[FAIL] {name}: {error}")


def test_storage():
    """Test access to the private Blob container."""
    client = BlobServiceClient(
        account_url=os.environ["AZURE_STORAGE_ACCOUNT_URL"],
        credential=credential,
    )

    container = client.get_container_client(
        os.environ["AZURE_STORAGE_CONTAINER_NAME"]
    )

    container.get_container_properties()

    return "Private Blob container accessible"


def test_search():
    """Test Azure AI Search index management access."""
    client = SearchIndexClient(
        endpoint=os.environ["AZURE_SEARCH_ENDPOINT"],
        credential=credential,
    )

    indexes = list(client.list_index_names())

    return f"Connected successfully; {len(indexes)} index(es)"


def get_openai_client():
    """Create a passwordless Azure OpenAI client."""
    token_provider = get_bearer_token_provider(
        credential,
        "https://cognitiveservices.azure.com/.default",
    )

    return AzureOpenAI(
        azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        api_version=os.environ["AZURE_OPENAI_API_VERSION"],
        azure_ad_token_provider=token_provider,
        timeout=30,
        max_retries=2,
    )


def test_embeddings():
    """Generate and validate a sample embedding."""
    client = get_openai_client()

    response = client.embeddings.create(
        model=os.environ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
        input="Banking customer identification policy",
    )

    dimensions = len(response.data[0].embedding)
    expected = int(os.environ["EMBEDDING_DIMENSIONS"])

    if dimensions != expected:
        raise ValueError(
            f"Expected {expected}, received {dimensions}"
        )

    return f"{dimensions} dimensions generated"


def test_chat():
    """Test GPT model response generation."""
    client = get_openai_client()

    response = client.chat.completions.create(
        model=os.environ["AZURE_OPENAI_CHAT_DEPLOYMENT"],
        messages=[
            {
                "role": "user",
                "content": "Reply with the single word READY.",
            }
        ],
        max_tokens=20,
        temperature=0,
    )

    answer = response.choices[0].message.content

    if not answer or not answer.strip():
        raise ValueError("Empty model response")

    return answer.strip()


# Execute all service connectivity tests
print("\nAZURE CONNECTIVITY VERIFICATION")
print("=" * 60)

run_test("Azure Blob Storage", test_storage)
run_test("Azure AI Search", test_search)
run_test("Azure OpenAI Embeddings", test_embeddings)
run_test("Azure OpenAI Chat", test_chat)

print("=" * 60)

if failures:
    print(f"VERIFICATION FAILED: {len(failures)} test(s)")
    raise SystemExit(1)

print("ALL AZURE CONNECTIVITY TESTS PASSED")
