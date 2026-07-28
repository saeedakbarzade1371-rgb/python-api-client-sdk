"""Shared Pydantic base model for typed SDK data objects."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ApiResponse[T](BaseModel):
    """Generic API response wrapper.

    Fields:
        data:   The payload returned by the endpoint.
        meta:   Optional metadata (pagination info, etc.).
        error:  Error details if request failed (client‑side).
    """

    data: T | None = None
    meta: dict[str, Any] = Field(default_factory=dict)
    error: dict[str, Any] | None = None

    model_config = ConfigDict(extra="allow")
