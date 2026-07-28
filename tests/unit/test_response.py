from __future__ import annotations

import json
import time

import pytest
import requests

from api_client.exceptions import (
    AuthenticationError,
    AuthorizationError,
    ClientError,
    NotFoundError,
    RateLimitError,
    SerializationError,
    ServerError,
)
from api_client.http.response import _parse_retry_after, parse_response


def _make_response(
    status, json_body=None, text_body="", content_type="application/json", headers=None
):
    resp = requests.Response()
    resp.status_code = status
    resp.headers["Content-Type"] = content_type
    if headers:
        resp.headers.update(headers)
    resp._content = json.dumps(json_body).encode() if json_body is not None else text_body.encode()
    resp.url = "https://api.example.com/test"
    return resp


class TestParseResponse:
    def test_json_200(self):
        assert parse_response(_make_response(200, {"id": 1})) == {"id": 1}

    def test_list_response(self):
        assert parse_response(_make_response(200, [1, 2, 3])) == [1, 2, 3]

    def test_empty_204(self):
        assert parse_response(_make_response(204, text_body="")) is None

    def test_text_response(self):
        resp = _make_response(200, text_body="OK", content_type="text/plain")
        assert parse_response(resp) == "OK"

    def test_401_raises(self):
        with pytest.raises(AuthenticationError):
            parse_response(_make_response(401))

    def test_403_raises(self):
        with pytest.raises(AuthorizationError):
            parse_response(_make_response(403))

    def test_404_raises(self):
        with pytest.raises(NotFoundError):
            parse_response(_make_response(404))

    def test_429_raises(self):
        with pytest.raises(RateLimitError):
            parse_response(_make_response(429))

    def test_500_raises(self):
        with pytest.raises(ServerError):
            parse_response(_make_response(500))

    def test_400_client_error(self):
        with pytest.raises(ClientError):
            parse_response(_make_response(400))

    def test_422_client_error(self):
        with pytest.raises(ClientError):
            parse_response(_make_response(422))

    def test_retry_after_integer(self):
        resp = _make_response(429, headers={"Retry-After": "30"})
        with pytest.raises(RateLimitError) as exc:
            parse_response(resp)
        assert exc.value.retry_after == 30.0

    def test_retry_after_http_date(self):
        from email.utils import formatdate

        # تاریخی در ۱۰ ساعت آینده
        future_ts = time.time() + 36000
        date_str = formatdate(future_ts, usegmt=True)
        resp = _make_response(429, headers={"Retry-After": date_str})
        with pytest.raises(RateLimitError) as exc:
            parse_response(resp)
        assert isinstance(exc.value.retry_after, float)
        assert exc.value.retry_after > 0

    def test_invalid_json_response(self):
        resp = _make_response(200, text_body="not json", content_type="application/json")
        with pytest.raises(SerializationError):
            parse_response(resp)

    def test_empty_body_with_no_content_type(self):
        resp = requests.Response()
        resp.status_code = 200
        resp._content = b""
        resp.headers["Content-Type"] = "text/plain"
        resp.url = "https://api.example.com/test"
        # parse_response برای بدنهٔ خالی None برمی‌گرداند (طبق منطق if not response.content)
        assert parse_response(resp) is None


class TestParseRetryAfter:
    def test_none(self):
        assert _parse_retry_after(None) is None

    def test_empty_string(self):
        assert _parse_retry_after("") is None

    def test_invalid_string(self):
        assert _parse_retry_after("invalid") is None
