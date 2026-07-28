import requests

from api_client.auth.api_key import ApiKeyAuth
from api_client.http.middleware import (
    AuthMiddleware,
    MiddlewarePipeline,
)


class TestMiddlewarePipeline:
    def test_order_is_preserved(self) -> None:
        order = []

        class TestMiddleware:
            def __init__(self, name):
                self.name = name

            def before_request(self, r):
                order.append(f"before_{self.name}")
                return r

            def after_response(self, r):
                order.append(f"after_{self.name}")
                return r

        pipe = MiddlewarePipeline([TestMiddleware("1"), TestMiddleware("2")])
        req = requests.Request("GET", "http://x.com").prepare()
        resp = requests.Response()
        resp.request = req
        pipe.process_request(req)
        pipe.process_response(resp)
        assert order == ["before_1", "before_2", "after_2", "after_1"]


class TestAuthMiddleware:
    def test_applies_headers(self) -> None:
        auth = ApiKeyAuth("test-key")
        mw = AuthMiddleware(auth)
        req = requests.Request("GET", "http://x.com").prepare()
        req = mw.before_request(req)
        assert req.headers["X-Api-Key"] == "test-key"
