
"""Manage shared API service dependencies."""

from fastapi import Request, HTTPException

from app.generation.rag_service import RAGService
from app.retrieval.search_service import SearchService


def get_rag_service(request: Request) -> RAGService:
    """Return the initialized RAG service."""

    service = getattr(
        request.app.state,
        "rag_service",
        None,
    )

    if service is None:
        raise HTTPException(
            status_code=503,
            detail="RAG service is unavailable.",
        )

    return service


def get_search_service(request: Request) -> SearchService:
    """Reuse the retrieval service from the RAG pipeline."""

    return get_rag_service(request).search_service
