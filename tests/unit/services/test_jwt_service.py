from datetime import datetime, UTC, timedelta
from uuid import uuid4

import pytest

from app.enums.token_type import TokenType
from app.exceptions.auth import InvalidTokenTypeError, ExpiredTokenError
from app.schemas.auth import IssuedToken
from app.services.jwt import JwtService
from app.settings import settings
from tests.conftest import FrozenClock


def test_create_access_token(
    jwt_service: JwtService,
):
    user_id = uuid4()

    issued = jwt_service.create_access_token(
        user_id=user_id,
    )

    assert isinstance(issued, IssuedToken)
    assert issued.token
    assert issued.payload.sub == user_id
    assert issued.payload.type is TokenType.ACCESS


def test_create_refresh_token(
    jwt_service: JwtService,
):
    user_id = uuid4()

    issued = jwt_service.create_refresh_token(
        user_id=user_id,
    )

    assert issued.payload.sub == user_id
    assert issued.payload.type is TokenType.REFRESH


def test_decode_access_token(
    jwt_service: JwtService,
):
    user_id = uuid4()

    created = jwt_service.create_access_token(
        user_id=user_id,
    )

    decoded = jwt_service.decode_access_token(
        created.token,
    )

    assert decoded.payload == created.payload


def test_decode_refresh_token(
    jwt_service: JwtService,
):
    user_id = uuid4()

    created = jwt_service.create_refresh_token(
        user_id=user_id,
    )

    decoded = jwt_service.decode_refresh_token(
        created.token,
    )

    assert decoded.payload == created.payload


def test_access_token_cannot_be_decoded_as_refresh(
    jwt_service: JwtService,
):
    token = jwt_service.create_access_token(
        user_id=uuid4(),
    )

    with pytest.raises(InvalidTokenTypeError):
        jwt_service.decode_refresh_token(
            token.token,
        )


def test_refresh_token_cannot_be_decoded_as_access(
    jwt_service: JwtService,
):
    token = jwt_service.create_refresh_token(
        user_id=uuid4(),
    )

    with pytest.raises(InvalidTokenTypeError):
        jwt_service.decode_access_token(
            token.token,
        )


def test_get_user_id(
    jwt_service: JwtService,
):
    user_id = uuid4()

    issued = jwt_service.create_access_token(
        user_id=user_id,
    )

    assert (
        jwt_service.get_user_id(
            issued.payload,
        )
        == user_id
    )

from app.exceptions.auth import InvalidTokenError


def test_decode_invalid_signature(
    jwt_service: JwtService,
):
    issued = jwt_service.create_access_token(
        user_id=uuid4(),
    )

    invalid = issued.token[:-1] + (
        "a"
        if issued.token[-1] != "a"
        else "b"
    )

    with pytest.raises(InvalidTokenError):
        jwt_service.decode(
            invalid,
        )

def test_decode_invalid_token(
    jwt_service: JwtService,
):
    with pytest.raises(InvalidTokenError):
        jwt_service.decode(
            "this is not a jwt",
        )


def test_decode_expired_token():
    now = datetime.now(UTC)

    creator = JwtService(
        settings=settings,
        clock=FrozenClock(now),
    )

    issued = creator.create_access_token(
        user_id=uuid4(),
    )

    decoder = JwtService(
        settings=settings,
        clock=FrozenClock(
            now + settings.jwt_access_token_ttl + timedelta(seconds=1),
        ),
    )

    with pytest.raises(ExpiredTokenError):
        decoder.decode(
            issued.token,
        )

def test_token_is_valid_before_expiration():
    now = datetime.now(UTC)

    creator = JwtService(
        settings=settings,
        clock=FrozenClock(now),
    )

    issued = creator.create_access_token(
        user_id=uuid4(),
    )

    decoder = JwtService(
        settings=settings,
        clock=FrozenClock(
            issued.payload.exp - timedelta(microseconds=1),
        ),
    )

    decoded = decoder.decode_access_token(
        issued.token,
    )

    assert decoded.payload.jti == issued.payload.jti


# pytest -vv tests/unit/services/test_jwt_service.py