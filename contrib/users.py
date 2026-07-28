"""Example typed endpoint for /users."""

from __future__ import annotations

from typing import Any

from api_client.client import ApiClient


class UsersClient:
    """High‑level client for the /users resource."""

    def __init__(self, client: ApiClient) -> None:
        self._client = client

    def list(self, **params: Any) -> Any:
        return self._client.get("/users", params=params)

    def get(self, user_id: int | str) -> Any:
        return self._client.get(f"/users/{user_id}")

    def create(self, data: dict[str, Any]) -> Any:
        return self._client.post("/users", json=data)

    def update(self, user_id: int | str, data: dict[str, Any]) -> Any:
        return self._client.patch(f"/users/{user_id}", json=data)

    def replace(self, user_id: int | str, data: dict[str, Any]) -> Any:
        return self._client.put(f"/users/{user_id}", json=data)

    def delete(self, user_id: int | str) -> None:
        self._client.delete(f"/users/{user_id}")
