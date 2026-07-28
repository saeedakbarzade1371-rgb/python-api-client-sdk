"""
Configuration management for the API Client SDK.

ClientConfig is the single source of truth for all runtime settings.
Values can be supplied directly or read from environment variables.
No HTTP I/O occurs here.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from types import MappingProxyType

from dotenv import load_dotenv

from api_client.constants import (
    DEFAULT_BACKOFF_FACTOR,
    DEFAULT_CONNECT_TIMEOUT,
    DEFAULT_MAX_RETRIES,
    DEFAULT_POOL_BLOCK,
    DEFAULT_POOL_CONNECTIONS,
    DEFAULT_POOL_MAXSIZE,
    DEFAULT_TIMEOUT,
    DEFAULT_USER_AGENT,
    EnvVar,
)
from api_client.validators import validate_base_url

load_dotenv()


@dataclass(frozen=True)
class ClientConfig:
    """Immutable configuration for ApiClient.

    Args:
        base_url:         Root URL of the target REST API (no trailing slash).
        timeout:          Read-timeout in seconds.
        connect_timeout:  Connection-timeout in seconds.
        max_retries:      Automatic retries on transient failures.
        backoff_factor:   Exponential back-off multiplier between retries.
        pool_connections: Number of urllib3 connection pools to cache.
        pool_maxsize:     Maximum connections per pool.
        pool_block:       Whether to block when the pool is at capacity.
        user_agent:       Value sent in the User-Agent header.
        verify_ssl:       Whether to verify TLS certificates.
        extra_headers:    Headers applied to every request.
    """

    base_url: str
    timeout: float = DEFAULT_TIMEOUT
    connect_timeout: float = DEFAULT_CONNECT_TIMEOUT
    max_retries: int = DEFAULT_MAX_RETRIES
    backoff_factor: float = DEFAULT_BACKOFF_FACTOR
    pool_connections: int = DEFAULT_POOL_CONNECTIONS
    pool_maxsize: int = DEFAULT_POOL_MAXSIZE
    pool_block: bool = DEFAULT_POOL_BLOCK
    user_agent: str = DEFAULT_USER_AGENT
    verify_ssl: bool = True
    extra_headers: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        # Ensure base_url is valid and normalised (trailing slash removed).
        validated = validate_base_url(self.base_url)
        if validated != self.base_url:
            object.__setattr__(self, "base_url", validated)
        # Make extra_headers truly immutable.
        object.__setattr__(self, "extra_headers", MappingProxyType(self.extra_headers))

    @classmethod
    def from_env(cls) -> ClientConfig:
        """Construct a ClientConfig from environment variables.

        Raises:
            ValueError: If BASE_URL is not set.
        """
        base_url = os.environ.get(EnvVar.BASE_URL)
        if not base_url:
            raise ValueError(f"Environment variable '{EnvVar.BASE_URL}' is required.")

        timeout_raw = os.environ.get(EnvVar.TIMEOUT)
        retries_raw = os.environ.get(EnvVar.MAX_RETRIES)

        return cls(
            base_url=base_url,
            timeout=float(timeout_raw) if timeout_raw else DEFAULT_TIMEOUT,
            max_retries=int(retries_raw) if retries_raw else DEFAULT_MAX_RETRIES,
        )
