from datetime import UTC, datetime, timedelta

from polyfactory import Use, Ignore
from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory
from uuid6 import uuid7

from app import models
from app.services.token_hasher import TokenHasher


_token_hasher = TokenHasher()


class RefreshTokenFactory(SQLAlchemyFactory[models.RefreshToken]):
    __model__ = models.RefreshToken

    jti = Use(uuid7)

    token_hash = Use(
        lambda: _token_hasher.hash(uuid7().hex),
    )

    expires_at = Use(
        lambda: datetime.now(UTC) + timedelta(days=30),
    )

    revoked_at = None
    user = Ignore()