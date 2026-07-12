from typing import Sequence
from typing import TYPE_CHECKING
from uuid import UUID

from advanced_alchemy.filters import LimitOffset
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService

from app import models
from app.repositories.role import RoleRepository
from app.repositories.user import UserRepository
from app.schemas import user
from app.services.exceptions import RoleNotFound, UserAlreadyExists
from app.services.password import PasswordService

if TYPE_CHECKING:
    pass


class UsersService(SQLAlchemyAsyncRepositoryService[models.User]):

    repository_type = UserRepository

    def __init__(
        self,
        *,
        session,
        auto_commit: bool,
        roles_repository: RoleRepository,
        password_service: PasswordService,
    ):
        super().__init__(
            session=session,
            auto_commit=auto_commit,
        )
        self.roles_repository = roles_repository
        self.password_service = password_service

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

    async def create_user(self, new_user: user.UserCreate) -> models.User:
        existing = await self.repository.get_one_or_none(
            email=new_user.email,
        )

        if existing is not None:
            raise UserAlreadyExists(new_user.email)

        roles = await self.roles_repository.list(
            models.Role.id.in_(new_user.role_ids),
        )

        if len(roles) != len(set(new_user.role_ids)):
            raise RoleNotFound()

        instance = models.User(
            first_name=new_user.first_name,
            last_name=new_user.last_name,
            email=new_user.email,
            description=new_user.description,
            password_hash=self.password_service.hash(new_user.password),
            roles=list(roles),
        )

        return await self.create(instance)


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
