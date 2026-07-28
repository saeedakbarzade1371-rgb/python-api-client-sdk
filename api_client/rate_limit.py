"""Rate‑limit handling with pluggable strategies."""

from __future__ import annotations

import asyncio
import time
from abc import ABC, abstractmethod

import requests

from api_client.logger import get_logger

_log = get_logger("rate_limit")


class BaseRateLimitStrategy(ABC):
    """Extract quota information from response headers."""

    @abstractmethod
    def parse(self, response: requests.Response) -> dict[str, float]:
        """Return a dict with keys 'limit', 'remaining', 'reset_at'."""
        ...


class StandardHeaderStrategy(BaseRateLimitStrategy):
    """Uses X-RateLimit-* headers."""

    def parse(self, response: requests.Response) -> dict[str, float]:
        try:
            return {
                "limit": float(response.headers.get("X-RateLimit-Limit", 0)),
                "remaining": float(response.headers.get("X-RateLimit-Remaining", 0)),
                "reset_at": float(response.headers.get("X-RateLimit-Reset", time.time())),
            }
        except (ValueError, TypeError):
            return {"limit": 0, "remaining": 0, "reset_at": time.time()}


class RateLimitHandler:
    """Proactive rate‑limit handler.

    Args:
        strategy:       Header parsing strategy.
        safety_margin:  Fraction of quota that triggers throttling.
    """

    def __init__(
        self,
        strategy: BaseRateLimitStrategy | None = None,
        safety_margin: float = 0.1,
    ) -> None:
        self._strategy = strategy or StandardHeaderStrategy()
        self._safety_margin = safety_margin
        self._limit: float = 0.0
        self._remaining: float = 0.0
        self._reset_at: float = time.time()

    def update(self, response: requests.Response) -> None:
        info = self._strategy.parse(response)
        self._limit = info["limit"]
        self._remaining = info["remaining"]
        self._reset_at = info["reset_at"]

    def wait_if_needed(self) -> None:
        """Synchronous wait – uses time.sleep."""
        if self._limit <= 0 or self._remaining > self._limit * self._safety_margin:
            return
        wait = max(self._reset_at - time.time(), 0)
        if wait > 0:
            _log.info("Rate‑limit low (remaining=%d), sleeping %.1fs", self._remaining, wait)
            time.sleep(wait)

    async def async_wait_if_needed(self) -> None:
        """Async wait – uses asyncio.sleep."""
        if self._limit <= 0 or self._remaining > self._limit * self._safety_margin:
            return
        wait = max(self._reset_at - time.time(), 0)
        if wait > 0:
            _log.info("Rate‑limit low (remaining=%d), sleeping %.1fs", self._remaining, wait)
            await asyncio.sleep(wait)
