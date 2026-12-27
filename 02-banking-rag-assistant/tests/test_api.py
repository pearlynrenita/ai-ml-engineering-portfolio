
"""Automated API tests without external Azure calls."""

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.generation.rag_service import (
    RAGResponse,
    Citation,
)
from app.generation.prompt_builder import ABSTENTION_MESSAGE
from app.retrieval.search_service import SearchResult


@pytest.fixture
def mock_rag_service():
    """Create a mock RAG service."""

    service = MagicMock()

    service.search_service.client.get_document_count.return_value = 48

    service.ask.return_value = RAGResponse(
        question="How often should high-risk customers undergo KYC review?",
        answer="High-risk customers must undergo KYC review every 12 months [S1].",
        status="answered",
        search_mode="hybrid",
        citations=[
            Citation(
                source_id="S1",
                chunk_id="test-chunk-001",
                filename="KYC_Policy.pdf",
                document_title="Know Your Customer Policy",
                page_number=5,
                section_title="Periodic KYC Review",
                source_url="https://example.com/KYC_Policy.pdf",
            )
        ],
        retrieved_chunks=5,
        context_sources=5,
        context_tokens=423,
        model="gpt-4.1-mini",
        prompt_tokens=804,
        completion_tokens=16,
        total_tokens=820,
        retrieval_latency_ms=400.0,
        llm_latency_ms=1600.0,
        total_latency_ms=2000.0,
        validation_message="Source identifiers validated.",
    )

    service.search_service.search.return_value = [
        SearchResult(
            chunk_id="test-chunk-001",
            filename="KYC_Policy.pdf",
            document_title="Know Your Customer Policy",
            source_url="https://example.com/KYC_Policy.pdf",
            page_number=5,
            section_title="Periodic KYC Review",
            chunk_number=1,
            content=(
                "High-risk customers must undergo "
                "KYC review every 12 months."
            ),
            token_count=15,
            score=0.0333,
        )
    ]

    return service



@pytest.fixture
def client(mock_rag_service, monkeypatch):
    """Start FastAPI with mocked Azure services."""

    monkeypatch.setenv(
        "ADMIN_API_KEY",
        "unit-test-admin-key",
    )

    monkeypatch.setenv(
        "APP_API_KEY",
        "unit-test-app-key",
    )

    with patch(
        "app.main.RAGService",
        return_value=mock_rag_service,
    ):

        with TestClient(
            app,
            raise_server_exceptions=False,
            headers={
                "X-API-Key": "unit-test-app-key"
            },
        ) as test_client:

            yield test_client


# --------------------------------------------------
# Health and readiness tests
# --------------------------------------------------

def test_health(client):

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_readiness(client):

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_readiness_dependency_failure(
    client,
    mock_rag_service,
):

    mock_rag_service.search_service.client.get_document_count.side_effect = (
        RuntimeError("Simulated search failure")
    )

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"


# --------------------------------------------------
# Ask endpoint tests
# --------------------------------------------------

def test_ask_success(client):

    response = client.post(
        "/api/v1/ask",
        json={
            "question": (
                "How often should high-risk customers "
                "undergo KYC review?"
            )
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "answered"
    assert "12 months" in data["answer"]
    assert data["citations"][0]["source_id"] == "S1"
    assert data["citations"][0]["page_number"] == 5


def test_ask_abstention(
    client,
    mock_rag_service,
):

    mock_rag_service.ask.return_value = RAGResponse(
        question="Who walked on the Moon first?",
        answer=ABSTENTION_MESSAGE,
        status="abstained",
        search_mode="hybrid",
    )

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "Who walked on the Moon first?"
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "abstained"
    assert response.json()["citations"] == []


@pytest.mark.parametrize(
    "payload",
    [
        {"question": ""},
        {"question": "   "},
        {"question": "a" * 2001},
        {"question": "KYC policy", "top_k": 0},
        {"question": "KYC policy", "top_k": 21},
        {"question": "KYC policy", "mode": "invalid"},
        {"question": "KYC policy", "unknown_field": True},
        {},
    ],
)
def test_invalid_ask_requests(client, payload):

    response = client.post(
        "/api/v1/ask",
        json=payload,
    )

    assert response.status_code == 422
    assert response.json()["error"] == "validation_error"
    assert response.json()["request_id"]


# --------------------------------------------------
# Search endpoint tests
# --------------------------------------------------

def test_search_success(client):

    response = client.post(
        "/api/v1/search",
        json={
            "query": "High-risk customer KYC review",
            "mode": "hybrid",
            "top_k": 5,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["result_count"] == 1
    assert data["results"][0]["filename"] == "KYC_Policy.pdf"


def test_search_document_filter(
    client,
    mock_rag_service,
):

    response = client.post(
        "/api/v1/search",
        json={
            "query": "KYC review",
            "filename": "KYC_Policy.pdf",
        },
    )

    assert response.status_code == 200

    mock_rag_service.search_service.search.assert_called_once_with(
        query="KYC review",
        mode="hybrid",
        top_k=5,
        filename="KYC_Policy.pdf",
    )


def test_invalid_search_request(client):

    response = client.post(
        "/api/v1/search",
        json={"query": ""},
    )

    assert response.status_code == 422


# --------------------------------------------------
# Administrator authentication and ingestion tests
# --------------------------------------------------

def test_ingestion_missing_key(client):

    response = client.post("/api/v1/ingest")

    assert response.status_code == 401
    assert response.json()["error"] == "unauthorized"


def test_ingestion_invalid_key(client):

    response = client.post(
        "/api/v1/ingest",
        headers={
            "X-Admin-API-Key": "incorrect-key"
        },
    )

    assert response.status_code == 401


def test_ingestion_authorized(client):

    summary = {
        "documents": 8,
        "content_pages": 48,
        "chunks": 48,
        "total_tokens": 2138,
        "minimum_chunk_tokens": 28,
        "maximum_chunk_tokens": 73,
        "average_chunk_tokens": 44.54,
        "embeddings": 48,
        "embedding_dimensions": 1536,
        "indexed_documents": 48,
        "elapsed_seconds": 7.91,
    }

    with patch(
        "app.api.ingestion.IngestionPipeline"
    ) as mock_pipeline:

        mock_pipeline.return_value.run.return_value = summary

        response = client.post(
            "/api/v1/ingest",
            headers={
                "X-Admin-API-Key": "unit-test-admin-key"
            },
        )

        assert response.status_code == 200
        assert response.json()["status"] == "completed"
        assert response.json()["indexed_documents"] == 48

        mock_pipeline.return_value.run.assert_called_once()


def test_ingestion_failure(client):

    with patch(
        "app.api.ingestion.IngestionPipeline"
    ) as mock_pipeline:

        mock_pipeline.return_value.run.side_effect = (
            RuntimeError("Internal ingestion failure")
        )

        response = client.post(
            "/api/v1/ingest",
            headers={
                "X-Admin-API-Key": "unit-test-admin-key"
            },
        )

        assert response.status_code == 500

        assert (
            "Internal ingestion failure"
            not in response.text
        )


def test_ingestion_conflict(client):

    from app.api.ingestion import ingestion_lock

    ingestion_lock.acquire()

    try:

        response = client.post(
            "/api/v1/ingest",
            headers={
                "X-Admin-API-Key": "unit-test-admin-key"
            },
        )

        assert response.status_code == 409

    finally:

        ingestion_lock.release()


# --------------------------------------------------
# Exception handling and observability tests
# --------------------------------------------------

def test_invalid_endpoint(client):

    response = client.get("/invalid-endpoint")

    assert response.status_code == 404
    assert response.json()["error"] == "not_found"


def test_invalid_http_method(client):

    response = client.get("/api/v1/ask")

    assert response.status_code == 405


def test_request_tracking_headers(client):

    response = client.get("/health")

    assert "X-Request-ID" in response.headers
    assert "X-Process-Time-Ms" in response.headers

    assert float(
        response.headers["X-Process-Time-Ms"]
    ) >= 0


def test_unique_request_ids(client):

    first = client.get("/health")
    second = client.get("/health")

    assert (
        first.headers["X-Request-ID"]
        != second.headers["X-Request-ID"]
    )


def test_unexpected_service_failure(
    client,
    mock_rag_service,
):

    mock_rag_service.ask.side_effect = RuntimeError(
        "Sensitive internal error"
    )

    response = client.post(
        "/api/v1/ask",
        json={"question": "KYC policy"},
    )

    assert response.status_code == 500

    assert (
        response.json()["error"]
        == "internal_server_error"
    )

    assert "Sensitive internal error" not in response.text


def test_swagger_available(client):

    response = client.get("/docs")

    assert response.status_code == 200

# --------------------------------------------------
# Application authentication tests
# --------------------------------------------------

def test_ask_missing_application_key(client):

    response = client.post(
        "/api/v1/ask",
        headers={"X-API-Key": ""},
        json={"question": "KYC policy"},
    )

    assert response.status_code == 401
    assert response.json()["error"] == "unauthorized"


def test_ask_invalid_application_key(client):

    response = client.post(
        "/api/v1/ask",
        headers={"X-API-Key": "incorrect-key"},
        json={"question": "KYC policy"},
    )

    assert response.status_code == 401


def test_search_invalid_application_key(client):

    response = client.post(
        "/api/v1/search",
        headers={"X-API-Key": "incorrect-key"},
        json={"query": "KYC policy"},
    )

    assert response.status_code == 401


def test_admin_key_cannot_replace_application_key(client):

    response = client.post(
        "/api/v1/ask",
        headers={
            "X-API-Key": "unit-test-admin-key"
        },
        json={"question": "KYC policy"},
    )

    assert response.status_code == 401
