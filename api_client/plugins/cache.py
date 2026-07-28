"""Simple in‑memory response cache middleware."""

from __future__ import annotations

import hashlib
import json
import time
from collections import OrderedDict
from typing import Any

import requests

from api_client.http.middleware import BaseMiddleware


class CacheMiddleware(BaseMiddleware):
    """Caches GET responses in‑memory with a TTL (Time‑To‑Live).

    Args:
        max_size: Maximum number of cached responses.
        ttl_seconds: How long a cached entry is valid.
    """

    def __init__(self, max_size: int = 100, ttl_seconds: float = 30.0) -> None:
        self._cache: OrderedDict[str, tuple[float, Any]] = OrderedDict()
        self._max_size = max_size
        self._ttl = ttl_seconds

    def before_request(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        # Only cache GET requests
        if request.method != "GET":
            return request
        key = self._cache_key(request)
        entry = self._cache.get(key)
        if entry and (time.time() - entry[0]) < self._ttl:
            # Create a response from cache and attach to request as a side effect
            cached_resp = requests.Response()
            cached_resp.status_code = 200
            cached_resp._content = json.dumps(entry[1]).encode()
            cached_resp.headers["Content-Type"] = "application/json"
            cached_resp.request = request
            raise _CachedResponseError(cached_resp)
        return request

    def after_response(self, response: requests.Response) -> requests.Response:
        if response.request.method == "GET" and response.status_code == 200:
            try:
                data = response.json()
            except Exception:
                return response
            key = self._cache_key(response.request)
            self._cache[key] = (time.time(), data)
            if len(self._cache) > self._max_size:
                self._cache.popitem(last=False)
        return response

    @staticmethod
    def _cache_key(request: requests.PreparedRequest) -> str:
        body = request.body
        if isinstance(body, bytes):
            body = body.decode()
        elif body is None:
            body = ""
        raw = (request.method or "") + (request.url or "") + body
        return hashlib.md5(raw.encode()).hexdigest()


class _CachedResponseError(Exception):
    """Internal exception to short‑circuit the request pipeline."""

    def __init__(self, response: requests.Response):
        self.response = response
