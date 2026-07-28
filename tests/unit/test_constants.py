from api_client.constants import (
    RETRY_STATUS_CODES,
    ContentType,
    HeaderName,
    HttpMethod,
)


def test_http_methods_are_strings() -> None:
    assert HttpMethod.GET == "GET"
    assert HttpMethod.POST == "POST"
    assert HttpMethod.PUT == "PUT"
    assert HttpMethod.PATCH == "PATCH"
    assert HttpMethod.DELETE == "DELETE"


def test_retry_status_codes_contains_expected() -> None:
    assert 429 in RETRY_STATUS_CODES
    assert 500 in RETRY_STATUS_CODES
    assert 502 in RETRY_STATUS_CODES
    assert 503 in RETRY_STATUS_CODES
    assert 504 in RETRY_STATUS_CODES


def test_retry_status_codes_excludes_success() -> None:
    assert 200 not in RETRY_STATUS_CODES
    assert 201 not in RETRY_STATUS_CODES


def test_retry_status_codes_is_immutable() -> None:
    import pytest

    with pytest.raises((AttributeError, TypeError)):
        RETRY_STATUS_CODES.add(400)  # type: ignore[attr-defined]


def test_content_type_values() -> None:
    assert ContentType.JSON == "application/json"


def test_header_name_values() -> None:
    assert HeaderName.AUTHORIZATION == "Authorization"
    assert HeaderName.CONTENT_TYPE == "Content-Type"
