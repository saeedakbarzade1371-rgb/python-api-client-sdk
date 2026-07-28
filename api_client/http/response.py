"""HTTP response parsing and error mapping."""

from __future__ import annotations

from collections.abc import MutableMapping
from typing import Any, Protocol

from api_client.exceptions import (
    AuthenticationError,
    AuthorizationError,
    ClientError,
    NotFoundError,
    RateLimitError,
    SerializationError,
    ServerError,
)
from api_client.logger import get_logger

_log = get_logger("http.response")


class ResponseProtocol(Protocol):
    """Structural interface for HTTP responses (requests / httpx / UnifiedResponse)."""

    @property
    def status_code(self) -> int: ...

    @property
    def url(self) -> str: ...

    @property
    def headers(self) -> MutableMapping[str, str]: ...

    @property
    def content(self) -> bytes: ...

    @property
    def text(self) -> str: ...

    def json(self) -> Any: ...


def parse_response(response: ResponseProtocol) -> Any:
    _log.debug("Response — status=%d url=%s", response.status_code, response.url)
    _raise_for_status(response)

    if response.status_code in {204, 205} or not response.content:
        return None

    content_type = response.headers.get("Content-Type", "")
    if "application/json" in content_type:
        return _parse_json(response)

    return response.text


def _raise_for_status(response: ResponseProtocol) -> None:
    status = response.status_code
    if status < 400:
        return

    body: Any
    try:
        body = response.json()
    except Exception:
        body = response.text or None

    if status == 401:
        raise AuthenticationError(
            "Authentication failed: invalid or missing credentials.",
            status_code=status,
            response_body=body,
        )
    if status == 403:
        raise AuthorizationError(
            "Forbidden: insufficient permissions for this resource.",
            status_code=status,
            response_body=body,
        )
    if status == 404:
        raise NotFoundError(
            f"Resource not found: {response.url}",
            status_code=status,
            response_body=body,
        )
    if status == 429:
        retry_after = _parse_retry_after(response.headers.get("Retry-After"))
        raise RateLimitError(
            "Rate limit exceeded.",
            status_code=status,
            response_body=body,
            retry_after=retry_after,
        )
    if 400 <= status < 500:
        raise ClientError(f"Client error {status}.", status_code=status, response_body=body)
    raise ServerError(f"Server error {status}.", status_code=status, response_body=body)


def _parse_retry_after(header_value: str | None) -> float | None:
    if not header_value:
        return None
    try:
        return float(header_value)
    except ValueError:
        pass
    try:
        import email.utils
        from datetime import UTC, datetime

        parsed_date = email.utils.parsedate_to_datetime(header_value)
        now = datetime.now(UTC)
        if parsed_date.tzinfo is None:
            parsed_date = parsed_date.replace(tzinfo=UTC)
        return (parsed_date - now).total_seconds()
    except (ValueError, TypeError):
        return None


def _parse_json(response: ResponseProtocol) -> Any:
    try:
        return response.json()
    except ValueError as exc:
        raise SerializationError(
            f"Failed to decode JSON: {exc}", status_code=response.status_code
        ) from exc
