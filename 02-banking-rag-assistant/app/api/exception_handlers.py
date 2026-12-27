
"""Centralized exception handling for the Banking RAG API."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from azure.core.exceptions import AzureError
from openai import (
    APIError,
    APITimeoutError,
    RateLimitError,
)


logger = logging.getLogger(__name__)


def error_response(
    request: Request,
    status_code: int,
    error: str,
    message: str,
    headers: dict | None = None,
):
    """Construct a consistent API error response."""

    return JSONResponse(
        status_code=status_code,
        content={
            "error": error,
            "message": message,
            "request_id": getattr(
                request.state,
                "request_id",
                None,
            ),
        },
        headers=headers,
    )


async def http_exception_handler(
    request: Request,
    exc: HTTPException,
):
    """Handle explicitly raised HTTP exceptions."""

    error_names = {
        400: "bad_request",
        401: "unauthorized",
        403: "forbidden",
        404: "not_found",
        405: "method_not_allowed",
        409: "conflict",
        429: "rate_limit_exceeded",
        500: "internal_server_error",
        503: "service_unavailable",
    }

    return error_response(
        request=request,
        status_code=exc.status_code,
        error=error_names.get(
            exc.status_code,
            "http_error",
        ),
        message=str(exc.detail),
        headers=exc.headers,
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    """Handle invalid API request bodies."""

    # Return field names without exposing input values
    invalid_fields = []

    for error in exc.errors():

        field = ".".join(
            str(part)
            for part in error["loc"]
        )

        invalid_fields.append(field)

    fields = ", ".join(
        dict.fromkeys(invalid_fields)
    )

    return error_response(
        request=request,
        status_code=422,
        error="validation_error",
        message=f"Invalid request fields: {fields}",
    )


async def rate_limit_exception_handler(
    request: Request,
    exc: RateLimitError,
):
    """Handle Azure OpenAI rate limits."""

    logger.warning("Azure OpenAI rate limit reached")

    headers = {}

    retry_after = exc.response.headers.get(
        "retry-after"
    )

    if retry_after:
        headers["Retry-After"] = retry_after

    return error_response(
        request=request,
        status_code=429,
        error="rate_limit_exceeded",
        message="AI service is busy. Please retry later.",
        headers=headers,
    )


async def timeout_exception_handler(
    request: Request,
    exc: APITimeoutError,
):
    """Handle Azure OpenAI request timeouts."""

    logger.warning("Azure OpenAI request timed out")

    return error_response(
        request=request,
        status_code=504,
        error="gateway_timeout",
        message="AI service request timed out.",
    )


async def dependency_exception_handler(
    request: Request,
    exc: Exception,
):
    """Handle external Azure service failures."""

    logger.error(
        "Azure dependency failure: %s",
        type(exc).__name__,
    )

    return error_response(
        request=request,
        status_code=503,
        error="dependency_unavailable",
        message="A required Azure service is unavailable.",
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
):
    """Handle unexpected application failures."""

    logger.error(
        "Unexpected application error: %s",
        type(exc).__name__,
    )

    return error_response(
        request=request,
        status_code=500,
        error="internal_server_error",
        message="An unexpected application error occurred.",
    )


def register_exception_handlers(app: FastAPI):
    """Register all centralized exception handlers."""

    app.add_exception_handler(
        HTTPException,
        http_exception_handler,
    )

    app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )

    app.add_exception_handler(
        RateLimitError,
        rate_limit_exception_handler,
    )

    app.add_exception_handler(
        APITimeoutError,
        timeout_exception_handler,
    )

    app.add_exception_handler(
        APIError,
        dependency_exception_handler,
    )

    app.add_exception_handler(
        AzureError,
        dependency_exception_handler,
    )

    app.add_exception_handler(
        Exception,
        unexpected_exception_handler,
    )
