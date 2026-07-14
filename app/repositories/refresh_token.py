from uuid import UUID

from advanced_alchemy.repository import SQLAlchemyAsyncRepository

from app import models
import sqlalchemy as sa

from app.services import Clock


class RefreshTokenRepository(SQLAlchemyAsyncRepository[models.RefreshToken]):
    model_type = models.RefreshToken

    async def get_by_jti(
        self,
        jti: UUID,
    ) -> models.RefreshToken | None:
        return await self.get_one_or_none(
            models.RefreshToken.jti == jti,
        )

    async def get_active_by_jti(
            self,
            jti: UUID,
    ) -> models.RefreshToken | None:
        return await self.get_one_or_none(
            models.RefreshToken.jti == jti,
            models.RefreshToken.revoked_at.is_(None),
            models.RefreshToken.expires_at > Clock.now(),
        )

    async def revoke(
        self,
        jti: UUID,
    ) -> None:
        await self.session.execute(
            sa.update(models.RefreshToken)
            .where(
                models.RefreshToken.jti == jti,
                models.RefreshToken.revoked_at.is_(None),
            )
            .values(
                revoked_at=Clock.now(),
            )
        )

    async def revoke_all_for_user(
        self,
        user_id: UUID,
    ) -> None:
        await self.session.execute(
            sa.update(models.RefreshToken)
            .where(
                models.RefreshToken.user_id == user_id,
                models.RefreshToken.revoked_at.is_(None),
            )
            .values(
                revoked_at=Clock.now(),
            )
        )

    async def delete_expired(
        self,
    ) -> int:
        result = await self.session.execute(
            sa.delete(models.RefreshToken)
            .where(
                sa.or_(
                    models.RefreshToken.expires_at < Clock.now(),
                    models.RefreshToken.revoked_at.is_not(None),
                )
            )
        )

        return result.rowcount or 0