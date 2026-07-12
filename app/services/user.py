from typing import Sequence
from typing import TYPE_CHECKING
from uuid import UUID

from advanced_alchemy.filters import LimitOffset
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from fastapi import HTTPException

from app import models
from app.repositories.user import UserRepository
from app.schemas import user

if TYPE_CHECKING:
    pass


class RoleNotFound:
    pass


class UsersService(SQLAlchemyAsyncRepositoryService[models.User]):

    repository_type = UserRepository

    async def list_users(self) -> Sequence[models.User]:
        return await self.get_many(models.User)


    async def list_users_paged(
            self,
            *,
            limit: int = 20,
            offset: int = 0,
    ):
        return await self.get_many_and_count(
            LimitOffset(limit=limit, offset=offset),
        )



    async def add_user(self, users: list[user.UserCreate]) -> Sequence[models.User]:
        return await self.create_many(
            [models.User(**u.model_dump()) for u in users]
        )


    async def upsert_user(self, users: list[user.User]) -> Sequence[models.User]:
        return await self.upsert_many(
            [models.User(**_user.model_dump(exclude={"user_id"})) for _user in users],
        )

    async def fetch(self, user_id: UUID) -> user.User:
        return await self.get_one(
            models.User.id == user_id,
        )
