
"""Question answering and document retrieval endpoints."""

import time
from dataclasses import asdict

from fastapi import APIRouter, Depends

from app.api.dependencies import (
    get_rag_service,
    get_search_service,
)

from app.api.schemas import (
    AskRequest,
    AskResponse,
    SearchRequest,
    SearchResponse,
    SearchResultResponse,
)

from app.generation.rag_service import RAGService
from app.retrieval.search_service import SearchService
from app.api.security import require_app_api_key

router = APIRouter(
    prefix="/api/v1",
    tags=["Banking RAG"],
    dependencies=[Depends(require_app_api_key)],
)


@router.post(
    "/ask",
    response_model=AskResponse,
    summary="Ask a banking policy question",
)
def ask_question(
    request: AskRequest,
    service: RAGService = Depends(get_rag_service),
):
    """Generate a grounded answer with source citations."""

    response = service.ask(
        question=request.question,
        mode=request.mode,
        top_k=request.top_k,
        filename=request.filename,
    )

    # Convert the RAG dataclass into an API response
    return AskResponse.model_validate(
        asdict(response)
    )


@router.post(
    "/search",
    response_model=SearchResponse,
    summary="Search banking policy documents",
)
def search_documents(
    request: SearchRequest,
    service: SearchService = Depends(get_search_service),
):
    """Retrieve relevant document chunks."""

    start_time = time.perf_counter()

    results = service.search(
        query=request.query,
        mode=request.mode,
        top_k=request.top_k,
        filename=request.filename,
    )

    latency_ms = round(
        (time.perf_counter() - start_time) * 1000,
        2,
    )

    return SearchResponse(
        query=request.query,
        mode=request.mode,
        result_count=len(results),
        results=[
            SearchResultResponse.model_validate(
                asdict(result)
            )
            for result in results
        ],
        latency_ms=latency_ms,
    )
