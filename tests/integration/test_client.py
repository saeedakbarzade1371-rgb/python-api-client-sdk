from __future__ import annotations

import pytest
import responses

from api_client.client import ApiClient
from api_client.exceptions import AuthenticationError


@pytest.fixture()
def client() -> ApiClient:
    with ApiClient("https://api.example.com") as c:
        yield c


class TestApiClientIntegration:
    @responses.activate
    def test_generic_get(self, client: ApiClient) -> None:
        responses.add(responses.GET, "https://api.example.com/status", json={"ok": True})
        assert client.get("/status") == {"ok": True}

    @responses.activate
    def test_generic_post(self, client: ApiClient) -> None:
        responses.add(responses.POST, "https://api.example.com/echo", json={"echo": "hello"})
        assert client.post("/echo", json={"msg": "hello"}) == {"echo": "hello"}

    @responses.activate
    def test_generic_put(self, client: ApiClient) -> None:
        responses.add(responses.PUT, "https://api.example.com/items/1", json={"id": 1})
        assert client.put("/items/1", json={"name": "updated"}) == {"id": 1}

    @responses.activate
    def test_generic_delete(self, client: ApiClient) -> None:
        responses.add(responses.DELETE, "https://api.example.com/items/1", status=204)
        assert client.delete("/items/1") is None

    @responses.activate
    def test_401_propagates(self, client: ApiClient) -> None:
        responses.add(responses.GET, "https://api.example.com/products", status=401)
        with pytest.raises(AuthenticationError):
            client.get("/products")

    def test_missing_base_url_raises(self) -> None:
        with pytest.raises(ValueError):
            ApiClient()
