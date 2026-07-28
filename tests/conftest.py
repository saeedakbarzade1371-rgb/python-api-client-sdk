"""Shared pytest fixtures."""

from __future__ import annotations

import pytest

from api_client.config import ClientConfig


@pytest.fixture()
def base_config() -> ClientConfig:
    """Minimal config with retries disabled for unit tests."""
    return ClientConfig(base_url="https://api.example.com", max_retries=0)
