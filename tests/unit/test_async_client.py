import asyncio
import json
from unittest.mock import AsyncMock, MagicMock

import pytest

from api_client.async_client import AsyncApiClient, UnifiedResponse
from api_client.config import ClientConfig
from api_client.exceptions import NetworkError, TimeoutError
from api_client.rate_limit import RateLimitHandler


@pytest.fixture
def async_client():
    return AsyncApiClient(base_url="https://api.example.com")


def test_async_client_init_with_config():
    config = ClientConfig(base_url="https://api.example.com")
    client = AsyncApiClient(config=config)
    assert client._config is config
    asyncio.run(client.close())


def test_async_client_missing_args():
    with pytest.raises(ValueError):
        AsyncApiClient()


@pytest.mark.asyncio
async def test_get_request_success():
    client = AsyncApiClient(base_url="https://api.example.com")
    # Mock httpx.AsyncClient.request
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.headers = {"Content-Type": "application/json"}
    mock_response.json.return_value = {"result": "ok"}
    mock_response.content = json.dumps({"result": "ok"}).encode()
    mock_response.url = "https://api.example.com/test"
    mock_response.text = json.dumps({"result": "ok"})

    client._client.request = AsyncMock(return_value=mock_response)
    result = await client.get("/test")
    assert result == {"result": "ok"}
    await client.close()


@pytest.mark.asyncio
async def test_get_timeout():
    client = AsyncApiClient(base_url="https://api.example.com")
    import httpx

    client._client.request = AsyncMock(side_effect=httpx.TimeoutException("timeout"))
    with pytest.raises(TimeoutError):
        await client.get("/test")
    await client.close()


@pytest.mark.asyncio
async def test_get_network_error():
    client = AsyncApiClient(base_url="https://api.example.com")
    import httpx

    client._client.request = AsyncMock(side_effect=httpx.ConnectError("conn refused"))
    with pytest.raises(NetworkError):
        await client.get("/test")
    await client.close()


@pytest.mark.asyncio
async def test_rate_limiter_async_called():
    client = AsyncApiClient(base_url="https://api.example.com")
    mock_limiter = MagicMock(spec=RateLimitHandler)
    mock_limiter.async_wait_if_needed = AsyncMock()
    client._rate_limiter = mock_limiter
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.headers = {}
    mock_response.json.return_value = {}
    mock_response.content = b"{}"
    mock_response.url = "https://api.example.com/test"
    mock_response.text = "{}"
    client._client.request = AsyncMock(return_value=mock_response)
    await client.get("/test")
    mock_limiter.async_wait_if_needed.assert_called_once()
    # update also should be called
    assert mock_limiter.update.called
    await client.close()


def test_unified_response():
    import httpx

    # ساخت یک httpx.Response ساده با mock
    resp = MagicMock(spec=httpx.Response)
    resp.status_code = 200
    resp.headers = {"Content-Type": "application/json"}
    resp.json.return_value = {"a": 1}
    resp.content = json.dumps({"a": 1}).encode()
    resp.url = "http://test.com"
    resp.text = json.dumps({"a": 1})
    unified = UnifiedResponse(resp)
    assert unified.status_code == 200
    assert unified.json() == {"a": 1}
    assert "application/json" in unified.headers["Content-Type"]
