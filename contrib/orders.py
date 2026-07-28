"""Example typed endpoint for /orders."""

from __future__ import annotations

from typing import Any

from api_client.client import ApiClient


class OrdersClient:
    """High‑level client for the /orders resource."""

    def __init__(self, client: ApiClient) -> None:
        self._client = client

    def list(self, **params: Any) -> Any:
        return self._client.get("/orders", params=params)

    def get(self, order_id: int | str) -> Any:
        return self._client.get(f"/orders/{order_id}")

    def create(self, data: dict[str, Any]) -> Any:
        return self._client.post("/orders", json=data)

    def update(self, order_id: int | str, data: dict[str, Any]) -> Any:
        return self._client.patch(f"/orders/{order_id}", json=data)

    def replace(self, order_id: int | str, data: dict[str, Any]) -> Any:
        return self._client.put(f"/orders/{order_id}", json=data)

    def delete(self, order_id: int | str) -> None:
        self._client.delete(f"/orders/{order_id}")
