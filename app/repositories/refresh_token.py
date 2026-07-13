from uuid import UUID

from advanced_alchemy.repository import SQLAlchemyAsyncRepository

from app import models


class RefreshTokenRepository(SQLAlchemyAsyncRepository[models.RefreshToken]):
    model_type = models.RefreshToken

    async def get_by_jti(
        self,
        jti: UUID,
    ) -> models.RefreshToken | None:
        ...

    async def revoke(
        self,
        jti: UUID,
    ) -> None:
        ...

    async def revoke_all_for_user(
        self,
        user_id: UUID,
    ) -> None:
        ...

    async def delete_expired(
        self,
    ) -> int:
        ...