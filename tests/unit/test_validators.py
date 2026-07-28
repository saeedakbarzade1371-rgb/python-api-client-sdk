from __future__ import annotations

import pytest

from api_client.exceptions import ValidationError
from api_client.validators import (
    validate_api_key,
    validate_base_url,
    validate_bearer_token,
    validate_endpoint_path,
    validate_query_params,
    validate_timeout,
)


class TestValidateBaseUrl:
    def test_valid_https(self) -> None:
        assert validate_base_url("https://api.example.com") == "https://api.example.com"

    def test_valid_http(self) -> None:
        assert validate_base_url("http://localhost:8000") == "http://localhost:8000"

    def test_strips_trailing_slash(self) -> None:
        assert validate_base_url("https://api.example.com/") == "https://api.example.com"

    def test_invalid_scheme_raises(self) -> None:
        with pytest.raises(ValidationError, match="scheme"):
            validate_base_url("ftp://api.example.com")

    def test_empty_raises(self) -> None:
        with pytest.raises(ValidationError):
            validate_base_url("")

    def test_no_host_raises(self) -> None:
        with pytest.raises(ValidationError, match="host"):
            validate_base_url("https://")


class TestValidateEndpointPath:
    def test_adds_leading_slash(self) -> None:
        assert validate_endpoint_path("products") == "/products"

    def test_preserves_leading_slash(self) -> None:
        assert validate_endpoint_path("/products/42") == "/products/42"

    def test_empty_raises(self) -> None:
        with pytest.raises(ValidationError):
            validate_endpoint_path("")

    def test_whitespace_raises(self) -> None:
        with pytest.raises(ValidationError):
            validate_endpoint_path("   ")


class TestValidateBearerToken:
    def test_valid_token(self) -> None:
        assert validate_bearer_token("abc123XYZ") == "abc123XYZ"

    def test_empty_raises(self) -> None:
        with pytest.raises(ValidationError):
            validate_bearer_token("")


class TestValidateApiKey:
    def test_valid_key(self) -> None:
        assert validate_api_key("my-api-key-123") == "my-api-key-123"

    def test_empty_raises(self) -> None:
        with pytest.raises(ValidationError):
            validate_api_key("")

    def test_space_raises(self) -> None:
        with pytest.raises(ValidationError):
            validate_api_key("invalid key")


class TestValidateQueryParams:
    def test_none_returns_empty_dict(self) -> None:
        assert validate_query_params(None) == {}

    def test_valid_dict(self) -> None:
        params = {"page": 1, "q": "test"}
        assert validate_query_params(params) == params

    def test_non_dict_raises(self) -> None:
        with pytest.raises(ValidationError):
            validate_query_params("not-a-dict")  # type: ignore[arg-type]

    def test_non_string_key_raises(self) -> None:
        with pytest.raises(ValidationError):
            validate_query_params({1: "value"})  # type: ignore[dict-item]


class TestValidateTimeout:
    def test_valid_float(self) -> None:
        assert validate_timeout(30.0) == 30.0

    def test_valid_int(self) -> None:
        assert validate_timeout(10) == 10.0

    def test_zero_raises(self) -> None:
        with pytest.raises(ValidationError):
            validate_timeout(0)

    def test_negative_raises(self) -> None:
        with pytest.raises(ValidationError):
            validate_timeout(-5)
