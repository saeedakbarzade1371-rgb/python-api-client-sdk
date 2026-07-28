"""Retry policy factory for the API Client SDK."""

from __future__ import annotations

from urllib3.util.retry import Retry

from api_client.constants import (
    DEFAULT_BACKOFF_FACTOR,
    DEFAULT_MAX_RETRIES,
    RETRY_STATUS_CODES,
)

# Only safe, idempotent methods are retried by default to avoid
# unintended side effects (e.g. duplicate POST/PATCH/DELETE).
_RETRYABLE_METHODS: frozenset[str] = frozenset({"GET", "HEAD", "OPTIONS"})


def build_retry_policy(
    *,
    total: int = DEFAULT_MAX_RETRIES,
    backoff_factor: float = DEFAULT_BACKOFF_FACTOR,
    status_forcelist: frozenset[int] = RETRY_STATUS_CODES,
    allowed_methods: frozenset[str] = _RETRYABLE_METHODS,
    raise_on_status: bool = False,
) -> Retry:
    """Build a configured urllib3 Retry instance.

    Back-off sleep between attempts:
        ``backoff_factor * (2 ** (attempt - 1))`` seconds.

    Args:
        total:            Maximum retry attempts.
        backoff_factor:   Multiplier for exponential back-off.
        status_forcelist: HTTP codes that trigger a retry.
        allowed_methods:  HTTP methods eligible for retry.
        raise_on_status:  Whether to raise after exhausting retries.

    Returns:
        A configured :class:`~urllib3.util.retry.Retry` object.
    """
    return Retry(
        total=total,
        backoff_factor=backoff_factor,
        status_forcelist=set(status_forcelist),
        allowed_methods=set(allowed_methods),
        raise_on_status=raise_on_status,
        respect_retry_after_header=True,
    )
