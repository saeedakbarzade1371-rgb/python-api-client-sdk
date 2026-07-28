"""Core HTTP request dispatcher with middleware pipeline."""

from __future__ import annotations

from typing import Any

import requests

from api_client.config import ClientConfig
from api_client.constants import HttpMethod
from api_client.exceptions import NetworkError, TimeoutError
from api_client.http.middleware import MiddlewarePipeline
from api_client.http.response import parse_response
from api_client.logger import get_logger
from api_client.validators import validate_endpoint_path, validate_query_params

_log = get_logger("http.request")


class RequestManager:
    """Dispatches HTTP requests through a middleware pipeline.

    Args:
        session:  Configured requests.Session.
        config:   SDK runtime configuration.
        pipeline: Middleware pipeline (auth, rate‑limit, logging, …).
    """

    def __init__(
        self,
        session: requests.Session,
        config: ClientConfig,
        pipeline: MiddlewarePipeline | None = None,
    ) -> None:
        self._session = session
        self._config = config
        self._pipeline = pipeline or MiddlewarePipeline()

    # ------------------------------------------------------------------
    # Public verbs
    # ------------------------------------------------------------------
    def get(
        self,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        timeout: float | tuple[float, float] | None = None,
        **kwargs: Any,
    ) -> Any:
        return self._request(HttpMethod.GET, path, params=params, timeout=timeout, **kwargs)

    def post(
        self,
        path: str,
        *,
        json: Any = None,
        params: dict[str, Any] | None = None,
        timeout: float | tuple[float, float] | None = None,
        **kwargs: Any,
    ) -> Any:
        return self._request(
            HttpMethod.POST, path, json=json, params=params, timeout=timeout, **kwargs
        )

    def put(
        self,
        path: str,
        *,
        json: Any = None,
        params: dict[str, Any] | None = None,
        timeout: float | tuple[float, float] | None = None,
        **kwargs: Any,
    ) -> Any:
        return self._request(
            HttpMethod.PUT, path, json=json, params=params, timeout=timeout, **kwargs
        )

    def patch(
        self,
        path: str,
        *,
        json: Any = None,
        params: dict[str, Any] | None = None,
        timeout: float | tuple[float, float] | None = None,
        **kwargs: Any,
    ) -> Any:
        return self._request(
            HttpMethod.PATCH, path, json=json, params=params, timeout=timeout, **kwargs
        )

    def delete(
        self,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        timeout: float | tuple[float, float] | None = None,
        **kwargs: Any,
    ) -> Any:
        return self._request(HttpMethod.DELETE, path, params=params, timeout=timeout, **kwargs)

    # ------------------------------------------------------------------
    # Private dispatcher
    # ------------------------------------------------------------------
    def _request(
        self,
        method: HttpMethod,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        timeout: float | tuple[float, float] | None = None,
        **kwargs: Any,
    ) -> Any:
        path = validate_endpoint_path(path)
        params = validate_query_params(params)
        url = f"{self._config.base_url}{path}"

        if isinstance(timeout, tuple):
            effective_timeout = timeout
        elif isinstance(timeout, (int, float)):
            effective_timeout = (self._config.connect_timeout, float(timeout))
        else:
            effective_timeout = (self._config.connect_timeout, self._config.timeout)

        req = requests.Request(method=method, url=url, params=params or None, **kwargs)
        prepared = self._session.prepare_request(req)

        prepared = self._pipeline.process_request(prepared)

        try:
            response = self._session.send(prepared, timeout=effective_timeout)
        except requests.exceptions.Timeout as exc:
            raise TimeoutError(f"Request timed out: {method} {url}") from exc
        except requests.exceptions.ConnectionError as exc:
            raise NetworkError(f"Connection failed: {method} {url}") from exc
        except requests.exceptions.RequestException as exc:
            raise NetworkError(f"Unexpected error during {method} {url}") from exc

        response.request = prepared  # reattach for logging middleware
        response = self._pipeline.process_response(response)

        return parse_response(response)
