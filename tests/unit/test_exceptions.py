import pytest

from api_client.exceptions import (
    ApiError,
    AuthenticationError,
    AuthorizationError,
    ClientError,
    NetworkError,
    NotFoundError,
    RateLimitError,
    SerializationError,
    ServerError,
    TimeoutError,
    ValidationError,
)

_ALL_EXCEPTIONS = [
    AuthenticationError,
    AuthorizationError,
    ClientError,
    RateLimitError,
    ValidationError,
    NotFoundError,
    ServerError,
    NetworkError,
    TimeoutError,
    SerializationError,
]


def test_all_inherit_from_api_error() -> None:
    for cls in _ALL_EXCEPTIONS:
        assert issubclass(cls, ApiError), f"{cls} must inherit from ApiError"


def test_api_error_stores_attributes() -> None:
    err = ApiError("oops", status_code=500, response_body={"detail": "err"})
    assert err.message == "oops"
    assert err.status_code == 500
    assert err.response_body == {"detail": "err"}


def test_api_error_repr() -> None:
    err = ApiError("oops", status_code=500)
    assert "500" in repr(err)
    assert "oops" in repr(err)


def test_rate_limit_error_retry_after() -> None:
    err = RateLimitError(retry_after=60.0, status_code=429)
    assert err.retry_after == 60.0
    assert err.status_code == 429


def test_validation_error_field() -> None:
    err = ValidationError("bad value", field="email")
    assert err.field == "email"


def test_client_error() -> None:
    err = ClientError("Bad Request", status_code=400)
    assert err.status_code == 400
    assert err.message == "Bad Request"


def test_exceptions_are_catchable_as_api_error() -> None:
    with pytest.raises(ApiError):
        raise AuthenticationError("bad creds", status_code=401)
