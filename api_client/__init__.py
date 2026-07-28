"""API Client SDK — a production-grade Python SDK for any REST API."""

from api_client.client import ApiClient
from api_client.config import ClientConfig
from api_client.exceptions import (
    ApiError,
    AuthenticationError,
    AuthorizationError,
    ClientError,
    NetworkError,
    NotFoundError,
    RateLimitError,
    SerializationError,
    ServerError,
    TimeoutError,
    ValidationError,
)
from api_client.logger import configure_default_logging
from api_client.models import ApiResponse
from api_client.pagination import (
    BasePaginator,
    CursorPaginator,
    OffsetPaginator,
    PagePaginator,
)
from api_client.rate_limit import RateLimitHandler

# Optional async client (requires httpx)
try:
    from api_client.async_client import AsyncApiClient  # noqa: F401
except ImportError:  # pragma: no cover
    AsyncApiClient = None  # type: ignore

__version__ = "0.1.0"
__all__ = [
    "ApiClient",
    "AsyncApiClient",
    "ClientConfig",
    "configure_default_logging",
    "ApiResponse",
    "RateLimitHandler",
    "PagePaginator",
    "OffsetPaginator",
    "CursorPaginator",
    "BasePaginator",
    "ApiError",
    "AuthenticationError",
    "AuthorizationError",
    "ClientError",
    "NetworkError",
    "NotFoundError",
    "RateLimitError",
    "SerializationError",
    "ServerError",
    "TimeoutError",
    "ValidationError",
]
