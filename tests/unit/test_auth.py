from __future__ import annotations

import pytest
import requests

from api_client.auth.api_key import ApiKeyAuth
from api_client.auth.bearer import BearerAuth
from api_client.auth.custom import CustomHeaderAuth
from api_client.exceptions import ValidationError


def _prepared(
    method: str = "GET", url: str = "https://api.example.com/"
) -> requests.PreparedRequest:
    return requests.Request(method, url).prepare()


class TestApiKeyAuth:
    def test_injects_default_header(self) -> None:
        auth = ApiKeyAuth("my-key-123")
        req = auth.apply(_prepared())
        assert req.headers["X-Api-Key"] == "my-key-123"

    def test_custom_header_name(self) -> None:
        auth = ApiKeyAuth("my-key", header_name="X-Custom-Key")
        req = auth.apply(_prepared())
        assert req.headers["X-Custom-Key"] == "my-key"

    def test_empty_key_raises(self) -> None:
        with pytest.raises(ValidationError):
            ApiKeyAuth("")

    def test_repr_masks_key(self) -> None:
        auth = ApiKeyAuth("secret-key-abcdef")
        assert "****" in repr(auth)
        assert "secr" in repr(auth)


class TestBearerAuth:
    def test_injects_authorization_header(self) -> None:
        auth = BearerAuth("abc123")
        req = auth.apply(_prepared())
        assert req.headers["Authorization"] == "Bearer abc123"

    def test_empty_token_raises(self) -> None:
        with pytest.raises(ValidationError):
            BearerAuth("")

    def test_repr_masks_token(self) -> None:
        auth = BearerAuth("mysecrettoken")
        assert "****" in repr(auth)


class TestCustomHeaderAuth:
    def test_injects_multiple_headers(self) -> None:
        auth = CustomHeaderAuth({"X-Tenant": "acme", "X-Version": "2"})
        req = auth.apply(_prepared())
        assert req.headers["X-Tenant"] == "acme"
        assert req.headers["X-Version"] == "2"

    def test_empty_dict_raises(self) -> None:
        with pytest.raises(ValidationError):
            CustomHeaderAuth({})

    def test_non_dict_raises(self) -> None:
        with pytest.raises(ValidationError):
            CustomHeaderAuth("not-a-dict")  # type: ignore[arg-type]
