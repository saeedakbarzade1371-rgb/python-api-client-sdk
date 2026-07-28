import time

import pytest
import requests

from api_client.plugins.cache import CacheMiddleware, _CachedResponseError
from api_client.plugins.circuit_breaker import CircuitBreakerMiddleware, CircuitBreakerOpenError


class TestCircuitBreaker:
    def test_opens_after_failures(self) -> None:
        cb = CircuitBreakerMiddleware(failure_threshold=2)
        req = requests.Request("GET", "http://x.com").prepare()
        # no error before threshold
        for _ in range(2):
            cb.before_request(req)
            resp = requests.Response()
            resp.status_code = 500
            cb.after_response(resp)
        # now should raise
        with pytest.raises(CircuitBreakerOpenError):
            cb.before_request(req)

    def test_recovery_after_timeout(self, monkeypatch) -> None:
        fake_time = 0.0

        def fake_time_fn():
            return fake_time

        monkeypatch.setattr(time, "time", fake_time_fn)
        cb = CircuitBreakerMiddleware(failure_threshold=1, recovery_timeout=10)
        req = requests.Request("GET", "http://x.com").prepare()
        cb.before_request(req)
        resp = requests.Response()
        resp.status_code = 500
        cb.after_response(resp)
        fake_time = 5  # less than timeout
        with pytest.raises(CircuitBreakerOpenError):
            cb.before_request(req)
        fake_time = 15  # after recovery
        cb.before_request(req)  # should not raise


class TestCacheMiddleware:
    def test_caches_get_response(self) -> None:
        cache = CacheMiddleware(ttl_seconds=60)
        req = requests.Request("GET", "http://x.com/api").prepare()
        # first request should pass
        cache.before_request(req)  # no exception
        # simulate a response
        resp = requests.Response()
        resp.status_code = 200
        resp._content = b'{"key":"value"}'
        resp.request = req
        cache.after_response(resp)

        # second identical request should raise _CachedResponseException
        with pytest.raises(_CachedResponseError) as exc:
            cache.before_request(req)
        assert exc.value.response.json() == {"key": "value"}
