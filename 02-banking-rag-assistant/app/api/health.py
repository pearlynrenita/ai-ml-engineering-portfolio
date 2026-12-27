
"""Health and readiness endpoints for the Banking RAG API."""

import os
import logging

from fastapi import APIRouter, Request, Response

from app.api.schemas import (
    HealthResponse,
    ReadinessResponse,
)


router = APIRouter(tags=["Health and Readiness"])

logger = logging.getLogger(__name__)


@router.get(
    "/health",
    response_model=HealthResponse,
)
def health():
    """Check whether the application is running."""

    return HealthResponse(
        status="healthy",
        application=os.getenv(
            "APP_NAME",
            "Cloud-Native Banking RAG Assistant",
        ),
        version=os.getenv("APP_VERSION", "1.0.0"),
        environment=os.getenv("APP_ENV", "development"),
    )


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    responses={
        503: {"model": ReadinessResponse}
    },
)
def readiness(request: Request, response: Response):
    """Check service initialization and search connectivity."""

    dependencies = {
        "rag_service": "unavailable",
        "azure_ai_search": "unavailable",
        "azure_openai_client": "unavailable",
    }

    service = getattr(
        request.app.state,
        "rag_service",
        None,
    )

    if service is not None:

        dependencies["rag_service"] = "ready"

        # Check live Azure AI Search connectivity
        try:

            service.search_service.client.get_document_count()

            dependencies["azure_ai_search"] = "ready"

        except Exception as exc:

            logger.warning(
                "Search readiness check failed: %s",
                type(exc).__name__,
            )

        # Check Azure OpenAI client initialization
        if getattr(service.llm_service, "client", None) is not None:

            dependencies["azure_openai_client"] = "ready"

    is_ready = all(
        status == "ready"
        for status in dependencies.values()
    )

    if not is_ready:
        response.status_code = 503

    return ReadinessResponse(
        status="ready" if is_ready else "not_ready",
        dependencies=dependencies,
    )
