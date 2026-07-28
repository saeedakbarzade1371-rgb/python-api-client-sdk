"""API-Key authentication strategy."""

from __future__ import annotations

import requests

from api_client.auth.base import BaseAuth
from api_client.constants import HeaderName
from api_client.validators import validate_api_key


class ApiKeyAuth(BaseAuth):
    """Injects an API key into a request header.

    Args:
        api_key:     The API key value.
        header_name: Header to carry the key. Defaults to X-Api-Key.
    """

    def __init__(
        self,
        api_key: str,
        header_name: str = HeaderName.X_API_KEY,
    ) -> None:
        self._api_key = validate_api_key(api_key)
        self._header_name = header_name

    def apply(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        request.headers[self._header_name] = self._api_key
        return request

    def __repr__(self) -> str:
        masked = f"{self._api_key[:4]}{'*' * max(0, len(self._api_key) - 4)}"
        return f"ApiKeyAuth(api_key={masked!r}, header={self._header_name!r})"
