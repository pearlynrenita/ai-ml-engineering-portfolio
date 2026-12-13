import os
import secrets

from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader

# Define the API key header
api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def verify_api_key(
    api_key: str | None = Security(api_key_header)
) -> None:

    # Retrieve the configured API key from the environment
    expected_api_key = os.getenv("CREDIT_RISK_API_KEY")

    # Reject requests if the server key is not configured
    if not expected_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service unavailable"
        )

    # Validate the supplied API key securely
    if not api_key or not secrets.compare_digest(
        api_key.encode("utf-8"),
        expected_api_key.encode("utf-8")
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )