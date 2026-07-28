"""Bearer-token authentication strategy."""

from __future__ import annotations

import requests

from api_client.auth.base import BaseAuth
from api_client.constants import HeaderName
from api_client.validators import validate_bearer_token


class BearerAuth(BaseAuth):
    """Adds an ``Authorization: Bearer <token>`` header.

    Args:
        token: The raw bearer token (without the 'Bearer ' prefix).
    """

    def __init__(self, token: str) -> None:
        self._token = validate_bearer_token(token)

    def apply(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        request.headers[HeaderName.AUTHORIZATION] = f"Bearer {self._token}"
        return request

    def __repr__(self) -> str:
        masked = f"{self._token[:4]}{'*' * max(0, len(self._token) - 4)}"
        return f"BearerAuth(token={masked!r})"
