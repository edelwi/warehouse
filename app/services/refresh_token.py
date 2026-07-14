from datetime import datetime
from uuid import UUID

from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy import orm

from app import models
from app.exceptions.auth import (
    RefreshTokenNotFound,
    RefreshTokenRevoked,
    RefreshTokenExpired,
    InvalidRefreshToken,
)
from app.repositories.refresh_token import RefreshTokenRepository
from app.schemas.auth import IssuedToken

from app.services import Clock, TokenHasher

from typing import TYPE_CHECKING


# if TYPE_CHECKING:

class RefreshTokensService(
    SQLAlchemyAsyncRepositoryService[models.RefreshToken],
):
    repository_type = RefreshTokenRepository

    def __init__(
        self,
        *,
        token_hasher: TokenHasher,
        clock: Clock,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self.token_hasher = token_hasher
        self.clock = clock

    async def issue(
        self,
        *,
        user_id: UUID,
        token: IssuedToken,
    ) -> models.RefreshToken:
        instance = models.RefreshToken(
            user_id=user_id,
            jti=token.payload.jti,
            token_hash=self.token_hasher.hash(token.token),
            expires_at=token.payload.exp,
        )

        return await self.create(instance)

    # async def issue(
    #         self,
    #         *,
    #         user_id: UUID,
    #         token: IssuedToken,
    # ) -> models.RefreshToken:
    #     instance = models.RefreshToken(
    #         user_id=user_id,
    #         jti=token.payload.jti,
    #         token_hash=self.token_hasher.hash(token.token),
    #         expires_at=token.payload.exp,
    #     )
    #
    #     self.repository.session.add(instance)
    #
    #     try:
    #         await self.repository.session.flush()
    #     except Exception as exc:
    #         print(type(exc))
    #         print(type(exc.__cause__))
    #         print(type(exc.__context__))
    #
    #         print("CAUSE =", repr(exc.__cause__))
    #         print("CONTEXT =", repr(exc.__context__))
    #
    #         raise
    #
    #     return instance

    async def get_by_jti(
        self,
        jti: UUID,
    ) -> models.RefreshToken | None:
        return await self.repository.get_by_jti(jti)

    async def verify(
        self,
        *,
        token: IssuedToken,
    ) -> models.RefreshToken:
        instance = await self.get_one_or_none(
            models.RefreshToken.jti == token.payload.jti,
            load=[
                orm.selectinload(models.RefreshToken.user),
            ],
        )
        # refresh_token = await self.repository.get_by_jti(
        #     token.payload.jti,
        # )

        if instance is None:
            raise RefreshTokenNotFound()

        if instance.revoked_at is not None:
            raise RefreshTokenRevoked()

        if instance.expires_at <= self.clock.now():
            raise RefreshTokenExpired()

        token_hash = self.token_hasher.hash(
            token.token,
        )

        if token_hash != instance.token_hash:
            raise InvalidRefreshToken()

        return instance

    async def revoke(
            self,
            token: models.RefreshToken,
    ) -> models.RefreshToken:
        if token.revoked_at is not None:
            return token

        token.revoked_at = self.clock.now()

        return await self.repository.update(
            token,
            attribute_names={"revoked_at"},
        )

    async def revoke_by_jti(
        self,
        jti: UUID,
    ) -> None:
        token = await self.get_by_jti(jti)

        if token is None:
            return

        await self.revoke(token)

    async def revoke_all(
        self,
        user_id: UUID,
    ) -> int:
        tokens = await self.list(
            models.RefreshToken.user_id == user_id,
            models.RefreshToken.revoked_at.is_(None),
        )

        for token in tokens:
            token.revoked_at = self.clock.now()

        if tokens:
            await self.update_many(tokens)

        return len(tokens)

    async def delete_expired(
        self,
    ) -> int:
        tokens = await self.list(
            models.RefreshToken.expires_at < self.clock.now(),
        )

        if not tokens:
            return 0

        await self.delete_many(tokens)

        return len(tokens)

    async def rotate(
            self,
            *,
            old_token: models.RefreshToken,
            user_id: UUID,
            token: IssuedToken,
    ) -> models.RefreshToken:
        old_token.revoked_at = self.clock.now()

        new_token = models.RefreshToken(
            jti=token.payload.jti,
            user_id=user_id,
            token_hash=self.token_hasher.hash(token.token),
            expires_at=token.payload.exp,
        )

        self.repository.session.add(new_token)

        await self.repository.session.flush()

        await self.repository.session.refresh(new_token)

        if self.repository.auto_commit:
            await self.repository.session.commit()

        return new_token
