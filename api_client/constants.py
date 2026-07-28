"""
Project-wide immutable constants.

No logic, no functions, no classes, no I/O.
Every module in the SDK imports from here to eliminate magic strings/numbers.
"""

from __future__ import annotations

from enum import StrEnum

# ---------------------------------------------------------------------------
# Package metadata
# ---------------------------------------------------------------------------
PACKAGE_NAME: str = "api-client-sdk"
PACKAGE_VERSION: str = "0.1.0"
DEFAULT_USER_AGENT: str = f"{PACKAGE_NAME}/{PACKAGE_VERSION} Python"


# ---------------------------------------------------------------------------
# HTTP Methods
# ---------------------------------------------------------------------------
class HttpMethod(StrEnum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"


# ---------------------------------------------------------------------------
# Header names
# ---------------------------------------------------------------------------
class HeaderName(StrEnum):
    AUTHORIZATION = "Authorization"
    CONTENT_TYPE = "Content-Type"
    ACCEPT = "Accept"
    USER_AGENT = "User-Agent"
    X_API_KEY = "X-Api-Key"


# ---------------------------------------------------------------------------
# Content types
# ---------------------------------------------------------------------------
class ContentType(StrEnum):
    JSON = "application/json"
    FORM_DATA = "multipart/form-data"
    XML = "application/xml"
    PLAIN = "text/plain"


# ---------------------------------------------------------------------------
# Default numeric settings
# ---------------------------------------------------------------------------
DEFAULT_TIMEOUT: float = 30.0
DEFAULT_CONNECT_TIMEOUT: float = 10.0
DEFAULT_MAX_RETRIES: int = 3
DEFAULT_BACKOFF_FACTOR: float = 0.5
DEFAULT_POOL_CONNECTIONS: int = 10
DEFAULT_POOL_MAXSIZE: int = 10
DEFAULT_POOL_BLOCK: bool = False

# ---------------------------------------------------------------------------
# Retry-eligible HTTP status codes (immutable)
# ---------------------------------------------------------------------------
RETRY_STATUS_CODES: frozenset[int] = frozenset({429, 500, 502, 503, 504})


# ---------------------------------------------------------------------------
# Environment variable names
# ---------------------------------------------------------------------------
class EnvVar(StrEnum):
    API_KEY = "API_KEY"
    API_TOKEN = "API_TOKEN"
    BASE_URL = "BASE_URL"
    TIMEOUT = "TIMEOUT"
    MAX_RETRIES = "MAX_RETRIES"
    LOG_LEVEL = "LOG_LEVEL"
