
"""Main application for the Cloud-Native Banking RAG API."""

import os
import logging

from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from starlette.concurrency import run_in_threadpool

from app.generation.rag_service import RAGService
from app.api.health import router as health_router
from app.api.rag import router as rag_router
from app.api.ingestion import router as ingestion_router
from app.api.exception_handlers import register_exception_handlers
from app.api.middleware import register_middleware

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


# Configure application logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("banking-rag")

APP_NAME = os.getenv(
    "APP_NAME",
    "Cloud-Native Banking RAG Assistant",
)

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
APP_ENV = os.getenv("APP_ENV", "development")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown."""

    logger.info("Starting %s", APP_NAME)

    # Initialize the shared RAG service
    app.state.rag_service = await run_in_threadpool(
        RAGService
    )

    logger.info("RAG service initialized successfully")

    try:

        yield

    finally:

        # Release Azure client resources
        logger.info("Closing application resources")

        try:
            await run_in_threadpool(
                app.state.rag_service.close
            )
        finally:
            app.state.rag_service = None

        logger.info("Application shutdown completed")


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "A cloud-native Retrieval-Augmented Generation API "
        "for fictional banking policies and operational "
        "knowledge retrieval, powered by Azure OpenAI "
        "and Azure AI Search."
    ),
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)
app.include_router(health_router)
app.include_router(health_router)
app.include_router(rag_router)
app.include_router(health_router)
app.include_router(rag_router)
app.include_router(ingestion_router)
register_exception_handlers(app)
register_middleware(app)

app.include_router(health_router)
app.include_router(rag_router)
app.include_router(ingestion_router)