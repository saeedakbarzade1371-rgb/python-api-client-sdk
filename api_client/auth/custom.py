"""Custom-header authentication strategy."""

from __future__ import annotations

import requests

from api_client.auth.base import BaseAuth
from api_client.exceptions import ValidationError


class CustomHeaderAuth(BaseAuth):
    """Injects one or more arbitrary headers.

    Useful for non-standard auth schemes (e.g. X-Auth-Token, Notion-Version).

    Args:
        headers: A mapping of header name → value pairs.
    """

    def __init__(self, headers: dict[str, str]) -> None:
        if not isinstance(headers, dict) or not headers:
            raise ValidationError("'headers' must be a non-empty dict.", field="headers")
        self._headers: dict[str, str] = dict(headers)

    def apply(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        request.headers.update(self._headers)
        return request

    def __repr__(self) -> str:
        return f"CustomHeaderAuth(headers={list(self._headers.keys())!r})"
