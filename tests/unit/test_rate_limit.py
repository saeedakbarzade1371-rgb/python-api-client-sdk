from __future__ import annotations

import time
from unittest.mock import patch

import requests

from api_client.rate_limit import RateLimitHandler


def _make_response(headers: dict[str, str]) -> requests.Response:
    resp = requests.Response()
    resp.headers.update(headers)
    return resp


class TestRateLimitHandler:
    def test_update_parses_headers(self) -> None:
        handler = RateLimitHandler()
        resp = _make_response(
            {
                "X-RateLimit-Limit": "100",
                "X-RateLimit-Remaining": "80",
                "X-RateLimit-Reset": "1600000000.0",
            }
        )
        handler.update(resp)
        assert handler._limit == 100
        assert handler._remaining == 80
        assert handler._reset_at == 1600000000.0

    def test_wait_if_needed_no_sleep_when_high_remaining(self) -> None:
        handler = RateLimitHandler(safety_margin=0.1)
        handler._limit = 100
        handler._remaining = 50  # above 10%
        with patch("time.sleep") as mock_sleep:
            handler.wait_if_needed()
        mock_sleep.assert_not_called()

    def test_wait_if_needed_sleeps_when_low_remaining(self) -> None:
        handler = RateLimitHandler(safety_margin=0.1)
        handler._limit = 100
        handler._remaining = 5  # below 10%
        handler._reset_at = time.time() + 2  # 2 seconds in future
        with patch("time.sleep") as mock_sleep:
            handler.wait_if_needed()
        mock_sleep.assert_called_once()
        args = mock_sleep.call_args[0][0]
        assert 1.5 <= args <= 2.5  # approximately 2 secs
