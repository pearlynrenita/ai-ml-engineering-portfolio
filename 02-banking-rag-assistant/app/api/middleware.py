
"""Request tracking and application observability."""

import time
import logging
import uuid

from fastapi import FastAPI, Request


logger = logging.getLogger(__name__)


def register_middleware(app: FastAPI):
    """Register request tracking middleware."""

    @app.middleware("http")
    async def track_request(request: Request, call_next):

        request_id = str(uuid.uuid4())

        request.state.request_id = request_id

        start_time = time.perf_counter()

        try:

            response = await call_next(request)

        except Exception:

            logger.error(
                "request_id=%s method=%s request_failed",
                request_id,
                request.method,
            )

            raise

        elapsed_ms = (
            time.perf_counter() - start_time
        ) * 1000

        response.headers["X-Request-ID"] = request_id

        response.headers["X-Process-Time-Ms"] = (
            f"{elapsed_ms:.2f}"
        )

        logger.info(
            "request_id=%s method=%s status=%s duration_ms=%.2f",
            request_id,
            request.method,
            response.status_code,
            elapsed_ms,
        )

        return response
