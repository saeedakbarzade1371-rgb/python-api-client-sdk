"""
Custom exception hierarchy for the API Client SDK.

All exceptions inherit from ApiError so callers can catch the broad base
class or a specific subclass as needed.
"""

from __future__ import annotations

from typing import Any


class ApiError(Exception):
    """Base exception for all SDK errors."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        response_body: Any = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.response_body = response_body

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"message={self.message!r}, "
            f"status_code={self.status_code!r})"
        )


class AuthenticationError(ApiError):
    """Raised when credentials are missing or malformed (HTTP 401)."""


class AuthorizationError(ApiError):
    """Raised when the caller lacks permission for the resource (HTTP 403)."""


class RateLimitError(ApiError):
    """Raised when the server returns HTTP 429."""

    def __init__(
        self,
        message: str = "Rate limit exceeded.",
        *,
        retry_after: float | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(message, **kwargs)
        self.retry_after = retry_after


class ClientError(ApiError):
    """Raised for generic 4xx errors not covered by more specific exceptions."""


class ValidationError(ApiError):
    """Raised when request parameters or body fail local validation."""

    def __init__(
        self,
        message: str,
        *,
        field: str | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(message, **kwargs)
        self.field = field


class NotFoundError(ApiError):
    """Raised when the requested resource does not exist (HTTP 404)."""


class ServerError(ApiError):
    """Raised on 5xx responses not covered by more specific exceptions."""


class NetworkError(ApiError):
    """Raised on connection-level failures (DNS, refused connection, etc.)."""


class TimeoutError(ApiError):  # noqa: A001
    """Raised when a request exceeds the configured timeout."""


class SerializationError(ApiError):
    """Raised when response deserialization fails."""
