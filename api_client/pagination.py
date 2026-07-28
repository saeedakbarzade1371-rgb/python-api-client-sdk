"""
Generic pagination engine for the API Client SDK.

Supports page‑based, offset‑based and cursor‑based strategies.
Each paginator is an iterable that yields parsed items lazily.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterator
from typing import Any

FetchPageCallable = Callable[..., Any]


class BasePaginator(ABC, Iterator[Any]):
    """Abstract base for all paginators.

    Subclasses must implement :meth:`_next_page` which fetches the next
    page of results and returns a tuple of ``(items, has_more)``.
    """

    def __init__(self, fetch_fn: FetchPageCallable, **params: Any) -> None:
        self._fetch = fetch_fn
        self._params = params
        self._buffer: list[Any] = []
        self._exhausted = False

    def __iter__(self) -> Iterator[Any]:
        return self

    def __next__(self) -> Any:
        if not self._buffer:
            if self._exhausted:
                raise StopIteration
            items, has_more = self._next_page()
            self._buffer.extend(items)
            if not has_more:
                self._exhausted = True
        if not self._buffer:
            raise StopIteration
        return self._buffer.pop(0)

    @abstractmethod
    def _next_page(self) -> tuple[list[Any], bool]:
        """Fetch the next page.

        Returns:
            A tuple of (list_of_items, has_more).
        """
        ...


class PagePaginator(BasePaginator):
    """Page‑based pagination using ``page`` and ``page_size`` query parameters.

    Assumes the API response contains ``items`` (list) and optionally
    ``total`` or ``next_page``.

    Args:
        fetch_fn: Callable that accepts ``page`` and ``page_size`` as
                  keyword arguments and returns the raw API response.
        page_size: Number of items per page (default 20).
        initial_page: Starting page number (default 1).
        **params: Additional query parameters forwarded to each call.
    """

    def __init__(
        self,
        fetch_fn: FetchPageCallable,
        *,
        page_size: int = 20,
        initial_page: int = 1,
        **params: Any,
    ) -> None:
        super().__init__(fetch_fn, **params)
        self._page_size = page_size
        self._current_page = initial_page

    def _next_page(self) -> tuple[list[Any], bool]:
        response = self._fetch(page=self._current_page, page_size=self._page_size, **self._params)
        items = response.get("items", [])
        # Determine if more pages exist.
        total = response.get("total")
        if total is not None:
            has_more = (self._current_page * self._page_size) < total
        else:
            # Fallback: assume there are more if we got a full page.
            has_more = len(items) == self._page_size
        self._current_page += 1
        return items, has_more


class OffsetPaginator(BasePaginator):
    """Offset‑based pagination using ``offset`` and ``limit`` query parameters.

    Args:
        fetch_fn: Callable that accepts ``offset`` and ``limit`` as
                  keyword arguments and returns the raw API response.
        limit: Number of items per request (default 20).
        initial_offset: Starting offset (default 0).
        **params: Additional query parameters forwarded to each call.
    """

    def __init__(
        self,
        fetch_fn: FetchPageCallable,
        *,
        limit: int = 20,
        initial_offset: int = 0,
        **params: Any,
    ) -> None:
        super().__init__(fetch_fn, **params)
        self._limit = limit
        self._offset = initial_offset

    def _next_page(self) -> tuple[list[Any], bool]:
        response = self._fetch(offset=self._offset, limit=self._limit, **self._params)
        items = response.get("items", [])
        total = response.get("total")
        if total is not None:
            has_more = (self._offset + self._limit) < total
        else:
            has_more = len(items) == self._limit
        self._offset += self._limit
        return items, has_more


class CursorPaginator(BasePaginator):
    """Cursor‑based pagination using a ``cursor`` parameter.

    The API response must contain ``items`` and a ``next_cursor`` field.
    When ``next_cursor`` is ``None`` or absent, pagination stops.

    Args:
        fetch_fn: Callable that accepts ``cursor`` as a keyword argument
                  and returns the raw API response.
        limit: Number of items per request (default 20).
        initial_cursor: Starting cursor (default ``None``).
        **params: Additional query parameters forwarded to each call.
    """

    def __init__(
        self,
        fetch_fn: FetchPageCallable,
        *,
        limit: int = 20,
        initial_cursor: str | None = None,
        **params: Any,
    ) -> None:
        super().__init__(fetch_fn, **params)
        self._limit = limit
        self._cursor = initial_cursor

    def _next_page(self) -> tuple[list[Any], bool]:
        response = self._fetch(cursor=self._cursor, limit=self._limit, **self._params)
        items = response.get("items", [])
        next_cursor = response.get("next_cursor")
        self._cursor = next_cursor
        return items, next_cursor is not None
