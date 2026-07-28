from __future__ import annotations

import pytest
import responses

from api_client.config import ClientConfig
from api_client.exceptions import NotFoundError
from api_client.http.request import RequestManager
from api_client.http.session import build_session


@pytest.fixture()
def manager(base_config: ClientConfig) -> RequestManager:
    return RequestManager(build_session(base_config), base_config)


class TestRequestManager:
    @responses.activate
    def test_get_success(self, manager: RequestManager) -> None:
        responses.add(responses.GET, "https://api.example.com/products", json={"results": []})
        assert manager.get("/products") == {"results": []}

    @responses.activate
    def test_get_with_params(self, manager: RequestManager) -> None:
        responses.add(responses.GET, "https://api.example.com/products", json=[])
        result = manager.get("/products", params={"page": 1})
        assert result == []

    @responses.activate
    def test_post_success(self, manager: RequestManager) -> None:
        responses.add(
            responses.POST, "https://api.example.com/products", json={"id": 1}, status=201
        )
        assert manager.post("/products", json={"name": "Widget"}) == {"id": 1}

    @responses.activate
    def test_patch_success(self, manager: RequestManager) -> None:
        responses.add(responses.PATCH, "https://api.example.com/products/1", json={"id": 1})
        assert manager.patch("/products/1", json={"price": 5}) == {"id": 1}

    @responses.activate
    def test_put_success(self, manager: RequestManager) -> None:
        responses.add(responses.PUT, "https://api.example.com/products/1", json={"id": 1})
        assert manager.put("/products/1", json={"name": "X", "price": 5}) == {"id": 1}

    @responses.activate
    def test_delete_returns_none(self, manager: RequestManager) -> None:
        responses.add(responses.DELETE, "https://api.example.com/products/1", status=204)
        assert manager.delete("/products/1") is None

    @responses.activate
    def test_404_propagates(self, manager: RequestManager) -> None:
        responses.add(responses.GET, "https://api.example.com/products/999", status=404)
        with pytest.raises(NotFoundError):
            manager.get("/products/999")

    def test_invalid_path_raises(self, manager: RequestManager) -> None:
        from api_client.exceptions import ValidationError

        with pytest.raises(ValidationError):
            manager.get("")
