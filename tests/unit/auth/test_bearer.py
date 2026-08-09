import pytest
from fastapi import HTTPException

from app.mcp.dependencies import extract_bearer_token


def test_extract_bearer_token():
    assert extract_bearer_token("Bearer abc123") == "abc123"


@pytest.mark.parametrize(
    "authorization",
    [
        None,
        "",
    ],
)
def test_extract_bearer_token_requires_authentication(
    authorization: str | None,
):
    with pytest.raises(HTTPException) as exc_info:
        extract_bearer_token(authorization)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Authentication required"
    assert exc_info.value.headers == {
        "WWW-Authenticate": "Bearer",
    }


@pytest.mark.parametrize(
    "authorization",
    [
        "Basic abc123",
        "Token abc123",
        "Bearer",
        "Bearer ",
        "Bearer\tabc123",
    ],
)
def test_extract_bearer_token_rejects_invalid_credentials(
    authorization: str,
):
    with pytest.raises(HTTPException) as exc_info:
        extract_bearer_token(authorization)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Invalid authentication credentials"
    assert exc_info.value.headers == {
        "WWW-Authenticate": "Bearer",
    }


@pytest.mark.parametrize(
    "scheme",
    [
        "bearer",
        "BEARER",
        "Bearer",
        "BeArEr",
    ],
)
def test_extract_bearer_token_is_case_insensitive(
    scheme: str,
):
    assert extract_bearer_token(f"{scheme} abc123") == "abc123"


def test_extract_bearer_token_preserves_token():
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.test.signature"

    assert extract_bearer_token(f"Bearer {token}") == token