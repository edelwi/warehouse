from typing import Sequence
from uuid import UUID

from advanced_alchemy.repository import SQLAlchemyAsyncRepository
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy import orm

from app import models
from app.schemas import user

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

class UsersRepository(SQLAlchemyAsyncRepositoryService[models.User]):
    class BaseRepository(SQLAlchemyAsyncRepository[models.User]):
        model_type = models.User

    repository_type = BaseRepository

    async def list_users(self) -> Sequence[models.User]:
        return await self.get_many(models.User)

    # async def list_users_paged(
    #         self,
    #         *,
    #         limit: int = 20,
    #         offset: int = 0,
    # ) -> tuple[Sequence[models.User], int]:
    #     return await self.get_many_and_count(
    #         limit=limit,
    #         offset=offset,
    #     )

    async def list_users_paged(
            self,
            *,
            limit: int = 20,
            offset: int = 0,
    ):
        return await self.get_many_and_count(
            limit=limit,
            offset=offset,
            # load=[
            #     orm.joinedload(models.User.role),
            # ],
            # load=[
            #     orm.selectinload(models.User.role),
            # ]
        )

    # async def list_users_paged(
    #         self,
    #         *,
    #         limit: int = 20,
    #         offset: int = 0,
    # ):
    #     return await self.repository.get_many_and_count(
    #         limit=limit,
    #         offset=offset,
    #         load=[orm.selectinload(user.User.roles)],
    #     )

    async def add_user(self, users: list[user.UserCreate]) -> Sequence[models.User]:
        return await self.create_many([models.User(**_user.model_dump()) for _user in users])

    async def upsert_user(self, users: list[user.User]) -> Sequence[models.User]:
        return await self.upsert_many(
            [models.User(**_user.model_dump(exclude={"user_id"})) for _user in users],
        )

    async def fetch(self, user_id: UUID) -> user.User:
        return await self.get_one(
            models.User.id == user_id,
        )
