"""Async client with middleware support (uses httpx)."""

from __future__ import annotations

from typing import Any

import httpx
import requests as sync_requests  # only for auth header extraction

from api_client.auth.base import BaseAuth
from api_client.config import ClientConfig
from api_client.logger import get_logger
from api_client.rate_limit import RateLimitHandler
from api_client.validators import validate_endpoint_path, validate_query_params

_log = get_logger("async_client")


class UnifiedResponse:
    """A lightweight wrapper around httpx.Response that satisfies the
    ResponseProtocol and avoids loading huge content unnecessarily.
    """

    def __init__(self, httpx_resp: httpx.Response) -> None:
        self._resp = httpx_resp

    @property
    def status_code(self) -> int:
        return self._resp.status_code

    @property
    def headers(self) -> dict[str, str]:
        return dict(self._resp.headers)

    @property
    def url(self) -> str:
        return str(self._resp.url)

    def json(self) -> Any:
        return self._resp.json()

    @property
    def content(self) -> bytes:
        # Accessing .content reads the full body, but it's already read by httpx internally.
        return self._resp.content

    @property
    def text(self) -> str:
        return self._resp.text


class AsyncApiClient:
    """Async REST API client.

    Args:
        base_url:        Root URL.
        auth:            Authentication strategy.
        config:          Full ClientConfig override.
        rate_limiter:    Rate limit handler (optional).
        **config_kwargs: Forwarded to ClientConfig.
    """

    def __init__(
        self,
        base_url: str | None = None,
        *,
        auth: BaseAuth | None = None,
        config: ClientConfig | None = None,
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
        self._client = httpx.AsyncClient(
            base_url=self._config.base_url,
            timeout=self._config.timeout,
            verify=self._config.verify_ssl,
            headers={"User-Agent": self._config.user_agent, **self._config.extra_headers},
        )

        # Apply auth headers if provided
        if auth:
            req = sync_requests.Request("GET", self._config.base_url)
            prepared = req.prepare()
            auth.apply(prepared)
            self._client.headers.update(prepared.headers)

        self._rate_limiter = rate_limiter

    async def __aenter__(self) -> AsyncApiClient:
        return self

    async def __aexit__(self, *_: Any) -> None:
        await self.close()

    async def close(self) -> None:
        await self._client.aclose()

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        timeout: float | None = None,
        **kwargs: Any,
    ) -> Any:
        path = validate_endpoint_path(path)
        params = validate_query_params(params)
        effective_timeout = timeout or self._config.timeout

        # Async rate‑limit check
        if self._rate_limiter:
            await self._rate_limiter.async_wait_if_needed()

        try:
            httpx_resp = await self._client.request(
                method=method,
                url=path,
                params=params,
                json=json,
                timeout=effective_timeout,
                **kwargs,
            )
        except httpx.TimeoutException as exc:
            from api_client.exceptions import TimeoutError

            raise TimeoutError(f"Async request timed out: {method} {path}") from exc
        except httpx.ConnectError as exc:
            from api_client.exceptions import NetworkError

            raise NetworkError(f"Async connection failed: {method} {path}") from exc
        except httpx.RequestError as exc:
            from api_client.exceptions import NetworkError

            raise NetworkError(f"Async request error: {method} {path}") from exc

        # Wrap response to uniform interface
        unified = UnifiedResponse(httpx_resp)

        # Update rate limiter (pass a fake requests.Response for strategy parsing)
        if self._rate_limiter:
            # The strategy expects a requests.Response, so we create a minimal one.
            sr = sync_requests.Response()
            sr.status_code = unified.status_code
            sr.headers.update(unified.headers)
            self._rate_limiter.update(sr)

        from api_client.http.response import parse_response

        return parse_response(unified)

    async def get(self, path: str, **kwargs: Any) -> Any:
        return await self._request("GET", path, **kwargs)

    async def post(self, path: str, **kwargs: Any) -> Any:
        return await self._request("POST", path, **kwargs)

    async def put(self, path: str, **kwargs: Any) -> Any:
        return await self._request("PUT", path, **kwargs)

    async def patch(self, path: str, **kwargs: Any) -> Any:
        return await self._request("PATCH", path, **kwargs)

    async def delete(self, path: str, **kwargs: Any) -> Any:
        return await self._request("DELETE", path, **kwargs)
