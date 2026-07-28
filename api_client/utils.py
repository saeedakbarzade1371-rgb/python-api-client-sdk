"""General utility functions — pure, no side effects."""

from __future__ import annotations

from typing import Any


def remove_none_values(mapping: dict[str, Any]) -> dict[str, Any]:
    """Return a shallow copy of mapping with None values removed.

    Useful when omitted fields and explicit nulls have different API semantics.
    """
    return {k: v for k, v in mapping.items() if v is not None}


def build_url(base_url: str, *segments: str | int) -> str:
    """Join a base URL with path segments.

    Example::

        build_url("https://api.example.com", "products", 42)
        # → "https://api.example.com/products/42"
    """
    joined = "/".join(str(s).strip("/") for s in segments if s != "")
    return f"{base_url.rstrip('/')}/{joined}"
