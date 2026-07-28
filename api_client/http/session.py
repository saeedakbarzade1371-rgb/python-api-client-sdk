"""HTTP session factory with retry adapters and connection pooling."""

from __future__ import annotations

import requests
from requests.adapters import HTTPAdapter

from api_client.config import ClientConfig
from api_client.constants import ContentType, HeaderName
from api_client.http.retry import build_retry_policy
from api_client.logger import get_logger

_log = get_logger("http.session")


def build_session(config: ClientConfig) -> requests.Session:
    """Create and configure a requests.Session.

    Configures:
    - Retry adapter with exponential back-off on both http:// and https://.
    - Connection pooling from config.
    - Default headers: Content-Type, Accept, User-Agent.

    Args:
        config: SDK runtime configuration.

    Returns:
        A fully configured requests.Session.
    """
    session = requests.Session()

    adapter = HTTPAdapter(
        max_retries=build_retry_policy(
            total=config.max_retries,
            backoff_factor=config.backoff_factor,
        ),
        pool_connections=config.pool_connections,
        pool_maxsize=config.pool_maxsize,
        pool_block=config.pool_block,
    )
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    session.headers.update(
        {
            HeaderName.CONTENT_TYPE: ContentType.JSON,
            HeaderName.ACCEPT: ContentType.JSON,
            HeaderName.USER_AGENT: config.user_agent,
            **config.extra_headers,
        }
    )
    session.verify = config.verify_ssl

    _log.debug("Session created — max_retries=%d.", config.max_retries)
    return session
