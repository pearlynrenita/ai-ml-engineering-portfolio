
"""Authentication dependencies for protected API endpoints."""

import os
import secrets

from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader


# Application user authentication
app_key_header = APIKeyHeader(
    name="X-API-Key",
    scheme_name="ApplicationAPIKey",
    auto_error=False,
)


# Administrator authentication
admin_key_header = APIKeyHeader(
    name="X-Admin-API-Key",
    scheme_name="AdminAPIKey",
    auto_error=False,
)


def validate_api_key(
    supplied_key: str | None,
    expected_key: str,
    role: str,
):
    """Securely validate an API key."""

    # Fail closed when the expected key is missing
    if not expected_key:

        raise HTTPException(
            status_code=503,
            detail=f"{role} authentication unavailable.",
        )

    if not supplied_key or not secrets.compare_digest(
        supplied_key.encode("utf-8"),
        expected_key.encode("utf-8"),
    ):

        raise HTTPException(
            status_code=401,
            detail=f"Invalid or missing {role.lower()} API key.",
        )


def require_app_api_key(
    api_key: str | None = Security(app_key_header),
):
    """Authenticate ordinary application users."""

    validate_api_key(
        supplied_key=api_key,
        expected_key=os.getenv("APP_API_KEY", ""),
        role="Application",
    )


def require_admin_api_key(
    api_key: str | None = Security(admin_key_header),
):
    """Authenticate document administrators."""

    validate_api_key(
        supplied_key=api_key,
        expected_key=os.getenv("ADMIN_API_KEY", ""),
        role="Administrator",
    )
