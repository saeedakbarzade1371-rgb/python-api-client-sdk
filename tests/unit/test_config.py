from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from api_client.config import ClientConfig
from api_client.constants import DEFAULT_MAX_RETRIES, DEFAULT_TIMEOUT
from api_client.exceptions import ValidationError


def test_defaults() -> None:
    cfg = ClientConfig(base_url="https://api.example.com")
    assert cfg.timeout == DEFAULT_TIMEOUT
    assert cfg.max_retries == DEFAULT_MAX_RETRIES
    assert cfg.verify_ssl is True
    assert cfg.extra_headers == {}


def test_frozen_raises_on_mutation() -> None:
    cfg = ClientConfig(base_url="https://api.example.com")
    with pytest.raises(FrozenInstanceError):
        cfg.timeout = 99  # type: ignore[misc]


def test_extra_headers_is_immutable() -> None:
    cfg = ClientConfig(base_url="https://api.example.com", extra_headers={"X-Test": "1"})
    with pytest.raises(TypeError):
        cfg.extra_headers["X-Test"] = "2"  # type: ignore[index]


def test_invalid_base_url_raises() -> None:
    with pytest.raises(ValidationError):
        ClientConfig(base_url="ftp://invalid")


def test_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BASE_URL", "https://env.example.com")
    monkeypatch.setenv("TIMEOUT", "15")
    monkeypatch.setenv("MAX_RETRIES", "5")

    cfg = ClientConfig.from_env()
    assert cfg.base_url == "https://env.example.com"
    assert cfg.timeout == 15.0
    assert cfg.max_retries == 5


def test_from_env_missing_base_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BASE_URL", raising=False)
    with pytest.raises(ValueError, match="BASE_URL"):
        ClientConfig.from_env()


def test_from_env_invalid_url_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BASE_URL", "ftp://bad")
    with pytest.raises(ValidationError):
        ClientConfig.from_env()
