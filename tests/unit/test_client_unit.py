from unittest.mock import Mock

import pytest

from api_client.auth import ApiKeyAuth, BearerAuth, CustomHeaderAuth
from api_client.client import ApiClient
from api_client.config import ClientConfig
from api_client.http.request import RequestManager


def test_client_creation_with_config_object():
    config = ClientConfig(base_url="https://api.example.com")
    client = ApiClient(config=config)
    assert client._config is config
    client.close()


def test_client_creation_with_base_url():
    client = ApiClient(base_url="https://api.example.com")
    assert client._config.base_url == "https://api.example.com"
    client.close()


def test_client_missing_base_url_and_config():
    with pytest.raises(ValueError):
        ApiClient()


def test_client_generic_methods_call_manager():
    client = ApiClient(base_url="https://api.example.com")
    mock_manager = Mock(spec=RequestManager)
    client._manager = mock_manager

    client.get("/test", params={"a": 1}, timeout=10.0)
    mock_manager.get.assert_called_once_with("/test", params={"a": 1}, timeout=10.0)

    client.post("/test", json={"key": "val"}, timeout=5.0)
    mock_manager.post.assert_called_once_with("/test", json={"key": "val"}, timeout=5.0)

    client.put("/test", json={"x": 1})
    mock_manager.put.assert_called_once_with("/test", json={"x": 1})

    client.patch("/test", json={"y": 2})
    mock_manager.patch.assert_called_once_with("/test", json={"y": 2})

    client.delete("/test", params={"id": 1})
    mock_manager.delete.assert_called_once_with("/test", params={"id": 1})

    client.close()


def test_authentication_via_api_key():
    client = ApiClient(base_url="https://api.example.com", auth=ApiKeyAuth("key123"))
    assert isinstance(client._auth, ApiKeyAuth)
    client.close()


def test_authentication_via_bearer():
    client = ApiClient(base_url="https://api.example.com", auth=BearerAuth("tok"))
    assert isinstance(client._auth, BearerAuth)
    client.close()


def test_custom_auth_takes_precedence():
    custom = CustomHeaderAuth({"X-Test": "1"})
    client = ApiClient(base_url="https://api.example.com", auth=custom)
    assert client._auth is custom
    client.close()


def test_no_authentication():
    client = ApiClient(base_url="https://api.example.com")
    assert client._auth is None
    client.close()


def test_repr():
    client = ApiClient(base_url="https://api.example.com")
    rep = repr(client)
    assert "ApiClient" in rep
    client.close()
