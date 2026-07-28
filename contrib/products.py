"""Example typed endpoint for /products."""

from __future__ import annotations

from typing import Any

from api_client.client import ApiClient


class ProductsClient:
    def __init__(self, client: ApiClient) -> None:
        self._client = client

    def list(self, **params: Any) -> Any:
        return self._client.get("/products", params=params)

    def get(self, product_id: int) -> Any:
        return self._client.get(f"/products/{product_id}")

    def create(self, data: dict) -> Any:
        return self._client.post("/products", json=data)

    def update(self, product_id: int, data: dict) -> Any:
        return self._client.patch(f"/products/{product_id}", json=data)

    def replace(self, product_id: int, data: dict) -> Any:
        return self._client.put(f"/products/{product_id}", json=data)

    def delete(self, product_id: int) -> None:
        self._client.delete(f"/products/{product_id}")
