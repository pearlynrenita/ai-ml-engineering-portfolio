
"""Protected banking document ingestion endpoint."""

import logging
from threading import Lock

from fastapi import APIRouter, Depends, HTTPException

from app.api.schemas import IngestionResponse
from app.api.security import require_admin_api_key
from app.ingestion.ingestion_pipeline import IngestionPipeline


router = APIRouter(
    prefix="/api/v1",
    tags=["Document Administration"],
)

logger = logging.getLogger(__name__)

ingestion_lock = Lock()


@router.post(
    "/ingest",
    response_model=IngestionResponse,
    dependencies=[Depends(require_admin_api_key)],
    summary="Ingest banking policy documents",
)
def ingest_documents():
    """Process and index documents from Azure Blob Storage."""

    # Prevent simultaneous ingestion within this process
    if not ingestion_lock.acquire(blocking=False):

        raise HTTPException(
            status_code=409,
            detail="Document ingestion is already running.",
        )

    try:

        logger.info("Document ingestion started")

        pipeline = IngestionPipeline()

        summary = pipeline.run()

        response = IngestionResponse(
            status="completed",
            **summary,
        )

        logger.info(
            "Document ingestion completed: %s indexed chunks",
            response.indexed_documents,
        )

        return response

    except Exception as exc:

        logger.error(
            "Document ingestion failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=500,
            detail="Document ingestion failed.",
        ) from exc

    finally:

        ingestion_lock.release()
