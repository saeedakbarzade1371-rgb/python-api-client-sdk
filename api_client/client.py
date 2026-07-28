"""ApiClient – generic sync client with pluggable middleware and DI."""

from __future__ import annotations

from typing import Any

from api_client.auth.base import BaseAuth
from api_client.config import ClientConfig
from api_client.http.middleware import (
    AuthMiddleware,
    BaseMiddleware,
    LoggingMiddleware,
    MiddlewarePipeline,
    RateLimitMiddleware,
)
from api_client.http.request import RequestManager
from api_client.http.session import build_session
from api_client.logger import get_logger
from api_client.rate_limit import RateLimitHandler

_log = get_logger("client")


class ApiClient:
    """High‑level REST API client with pluggable middleware.

    Instantiate once and reuse. Underlying session maintains a connection pool.

    Args:
        base_url:        Root URL of the target API.
        auth:            Authentication strategy.
        config:          Full ClientConfig override.
        middlewares:     Additional middleware instances.
        rate_limiter:    Rate limit handler (optional).
        **config_kwargs: Forwarded to ClientConfig when config is None.
    """

    def __init__(
        self,
        base_url: str | None = None,
        *,
        auth: BaseAuth | None = None,
        config: ClientConfig | None = None,
        middlewares: list[BaseMiddleware] | None = None,
        rate_limiter: RateLimitHandler | None = None,
        **config_kwargs: Any,
    ) -> None:
        if config is None:
            if base_url is None:
                raise ValueError("Either 'base_url' or 'config' must be provided.")
            self._config = ClientConfig(base_url=base_url, **config_kwargs)
        else:
            self._config = config

        self._auth = auth
        self._session = build_session(self._config)

        pipeline = MiddlewarePipeline()
        # Always add logging
        pipeline.add(LoggingMiddleware())
        # Auth middleware if provided
        if self._auth:
            pipeline.add(AuthMiddleware(self._auth))
        # Rate limiter if provided
        if rate_limiter:
            pipeline.add(RateLimitMiddleware(rate_limiter))
        # Any additional middlewares
        for mw in middlewares or []:
            pipeline.add(mw)

        self._manager = RequestManager(self._session, self._config, pipeline)

        _log.info("ApiClient initialised — base_url=%s", self._config.base_url)

    # Context manager
    def __enter__(self) -> ApiClient:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def close(self) -> None:
        self._session.close()

    # Generic HTTP methods
    def get(self, path: str, **kwargs: Any) -> Any:
        return self._manager.get(path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> Any:
        return self._manager.post(path, **kwargs)

    def put(self, path: str, **kwargs: Any) -> Any:
        return self._manager.put(path, **kwargs)

    def patch(self, path: str, **kwargs: Any) -> Any:
        return self._manager.patch(path, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> Any:
        return self._manager.delete(path, **kwargs)

    def __repr__(self) -> str:
        return f"ApiClient(base_url={self._config.base_url!r}, auth={self._auth!r})"
