from uuid import UUID

from advanced_alchemy.repository import SQLAlchemyAsyncRepository
from sqlalchemy import orm

from app import models


class UserRepository(SQLAlchemyAsyncRepository[models.User]):
    model_type = models.User

    async def get_by_email(
            self,
            email: str,
    ) -> models.User | None:
        return await self.get_one_or_none(
            models.User.email == email,
            load=[
                orm.selectinload(models.User.roles).selectinload(
                    models.Role.permissions,
                ),
            ],
        )

    async def require_with_permissions(
            self,
            user_id: UUID,
    ) -> models.User | None:
        return await self.get_one_or_none(
            models.User.id == user_id,
            load=[
                orm.selectinload(models.User.roles)
            .selectinload(models.Role.permissions),
            ],
        )