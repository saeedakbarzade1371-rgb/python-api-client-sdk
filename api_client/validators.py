"""
Input validation utilities for the API Client SDK.

All public functions raise ValidationError on failure.
No network I/O, no side effects.
"""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse

from api_client.exceptions import ValidationError

_BEARER_RE = re.compile(r"^[A-Za-z0-9\-._~+/]+=*$")
_API_KEY_RE = re.compile(r"^[\x21-\x7E]+$")  # printable ASCII, no spaces


def _require_non_empty_string(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"'{field}' must be a non-empty string.", field=field)
    return value.strip()


def validate_base_url(url: str) -> str:
    """Validate and normalise a base URL.

    Returns:
        The URL with trailing slash removed.

    Raises:
        ValidationError: If the URL is not a valid HTTP/HTTPS URL.
    """
    _require_non_empty_string(url, "base_url")
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValidationError(
            f"'base_url' scheme must be 'http' or 'https', got '{parsed.scheme}'.",
            field="base_url",
        )
    if not parsed.netloc:
        raise ValidationError("'base_url' must include a host.", field="base_url")
    return url.rstrip("/")


def validate_endpoint_path(path: str) -> str:
    """Validate an endpoint path fragment.

    Returns:
        The path with a leading slash ensured.
    """
    _require_non_empty_string(path, "path")
    return path if path.startswith("/") else f"/{path}"


def validate_bearer_token(token: str) -> str:
    """Validate a Bearer token (without the 'Bearer ' prefix).

    Raises:
        ValidationError: If the token is empty or contains invalid characters.
    """
    _require_non_empty_string(token, "token")
    if not _BEARER_RE.match(token):
        raise ValidationError("Bearer token contains invalid characters.", field="token")
    return token


def validate_api_key(key: str) -> str:
    """Validate an API key value.

    Raises:
        ValidationError: If the key is empty or contains non-printable characters.
    """
    _require_non_empty_string(key, "api_key")
    if not _API_KEY_RE.match(key):
        raise ValidationError(
            "API key contains invalid or non-printable characters.", field="api_key"
        )
    return key


def validate_query_params(params: dict[str, Any] | None) -> dict[str, Any]:
    """Validate query parameters mapping.

    Returns:
        Validated dict, or empty dict if params is None.
    """
    if params is None:
        return {}
    if not isinstance(params, dict):
        raise ValidationError("'params' must be a dict or None.", field="params")
    for key in params:
        if not isinstance(key, str):
            raise ValidationError(
                f"Query parameter keys must be strings; got '{type(key).__name__}'.",
                field="params",
            )
    return params


def validate_timeout(timeout: float) -> float:
    """Validate a timeout value is a positive number."""
    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValidationError("'timeout' must be a positive number.", field="timeout")
    return float(timeout)
