"""
Pluggable middleware pipeline for HTTP requests.

Allows cross-cutting concerns (auth, rate‑limit, logging, circuit‑breaker, …)
to be added transparently to both sync and async clients.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

import requests


class BaseMiddleware(ABC):
    """Contract for a request/response middleware."""

    @abstractmethod
    def before_request(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        """Called before the request is sent."""
        ...

    @abstractmethod
    def after_response(self, response: requests.Response) -> requests.Response:
        """Called after the response is received (even on error)."""
        ...


class AuthMiddleware(BaseMiddleware):
    """Applies a BaseAuth strategy to every request."""

    def __init__(self, auth: Any) -> None:
        from api_client.auth.base import BaseAuth

        self._auth: BaseAuth = auth

    def before_request(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        return self._auth.apply(request)

    def after_response(self, response: requests.Response) -> requests.Response:
        return response


class RateLimitMiddleware(BaseMiddleware):
    """Proactive rate‑limit handler using the configured strategy."""

    def __init__(self, handler: Any) -> None:
        from api_client.rate_limit import RateLimitHandler

        self._handler: RateLimitHandler = handler

    def before_request(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        self._handler.wait_if_needed()
        return request

    def after_response(self, response: requests.Response) -> requests.Response:
        self._handler.update(response)
        return response


class LoggingMiddleware(BaseMiddleware):
    """Structured logging with request‑id and duration."""

    def __init__(self, logger_name: str = "http.middleware") -> None:
        from api_client.logger import get_logger

        self._log = get_logger(logger_name)

    def before_request(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        request._start_time = __import__("time").perf_counter()  # type: ignore[attr-defined]
        return request

    def after_response(self, response: requests.Response) -> requests.Response:
        start = getattr(response.request, "_start_time", None)
        duration = (__import__("time").perf_counter() - start) if start else None
        self._log.info(
            "Request completed",
            extra={
                "method": response.request.method,
                "url": response.request.url,
                "status": response.status_code,
                "duration_ms": round(duration * 1000, 2) if duration else None,
            },
        )
        return response


class MiddlewarePipeline:
    """A chain of middlewares applied in order before request and reversed after."""

    def __init__(self, middlewares: list[BaseMiddleware] | None = None) -> None:
        self._middlewares = middlewares or []

    def add(self, middleware: BaseMiddleware) -> None:
        self._middlewares.append(middleware)

    def process_request(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        for mw in self._middlewares:
            request = mw.before_request(request)
        return request

    def process_response(self, response: requests.Response) -> requests.Response:
        for mw in reversed(self._middlewares):
            response = mw.after_response(response)
        return response
