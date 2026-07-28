"""Circuit breaker middleware (optional plugin)."""

from __future__ import annotations

import time

import requests

from api_client.http.middleware import BaseMiddleware


class CircuitBreakerMiddleware(BaseMiddleware):
    """Simple circuit breaker that stops sending requests after a configurable
    number of consecutive failures.

    Args:
        failure_threshold: Number of consecutive failures before opening.
        recovery_timeout:  Seconds to wait before trying again.
    """

    def __init__(self, failure_threshold: int = 5, recovery_timeout: float = 60.0) -> None:
        self._threshold = failure_threshold
        self._recovery = recovery_timeout
        self._failures = 0
        self._opened_at: float | None = None

    def before_request(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        if self._opened_at is not None and (time.time() - self._opened_at) < self._recovery:
            raise CircuitBreakerOpenError("Circuit breaker is open.")
        return request

    def after_response(self, response: requests.Response) -> requests.Response:
        if response.status_code >= 500:
            self._failures += 1
            if self._failures >= self._threshold:
                self._opened_at = time.time()
        else:
            self._failures = 0
            self._opened_at = None
        return response


class CircuitBreakerOpenError(Exception):
    """Raised when a request is blocked by the circuit breaker."""
