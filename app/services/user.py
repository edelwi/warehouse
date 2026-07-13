from typing import Sequence
from typing import TYPE_CHECKING
from uuid import UUID

from advanced_alchemy.filters import LimitOffset
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy import orm

from app import models
from app.exceptions.auth import InvalidCredentials
from app.repositories.role import RoleRepository
from app.repositories.user import UserRepository
from app.schemas import user
from app.exceptions.common import RoleNotFound, UserAlreadyExists, UserNotFound
from app.services import RolesService
from app.services.password import PasswordService
from app.services.password_policy import PasswordPolicy

if TYPE_CHECKING:
    pass


class UsersService(SQLAlchemyAsyncRepositoryService[models.User]):

    repository_type = UserRepository

    def __init__(
        self,
        *,
        session,
        auto_commit: bool,
        roles_service: RolesService,
        password_service: PasswordService,
        password_policy: PasswordPolicy,
    ):
        super().__init__(
            session=session,
            auto_commit=auto_commit,
        )
        self.roles_service = roles_service
        self.password_service = password_service
        self.password_policy = password_policy

    async def get_by_email(
            self,
            email: str,
    ) -> models.User | None:
        return await self.repository.get_by_email(email)

    async def get_with_permissions(
            self,
            user_id: UUID,
    ) -> models.User | None:
        return await self.repository.get_with_permissions(
            user_id,
        )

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

    # async def create_user(self, new_user: user.UserCreate) -> models.User:
    #     existing = await self.repository.get_one_or_none(
    #         email=new_user.email,
    #     )
    #
    #     if existing is not None:
    #         raise UserAlreadyExists(new_user.email)
    #
    #     roles = await self.roles_repository.list(
    #         models.Role.id.in_(new_user.role_ids),
    #     )
    #
    #     if len(roles) != len(set(new_user.role_ids)):
    #         raise RoleNotFound()
    #
    #     instance = models.User(
    #         first_name=new_user.first_name,
    #         last_name=new_user.last_name,
    #         email=new_user.email,
    #         description=new_user.description,
    #         password_hash=self.password_service.hash(new_user.password),
    #         roles=list(roles),
    #     )
    #
    #     return await self.create(instance)

    async def create_user(
            self,
            new_user: user.UserCreate,
    ) -> models.User:
        await self.roles_service.require(new_user.role_id)

        return await self.create(
            models.User(
                **new_user.model_dump(exclude={"password"}),
                password_hash=self.password_service.hash(new_user.password),
            )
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

    async def replace_roles(
            self,
            user_id: UUID,
            role_ids: Sequence[UUID],
    ) -> models.User:
        user = await self.require_with_roles(
            user_id,
        )

        roles = await self.roles_service.require_many(
            role_ids,
        )

        user.roles = list(roles)

        return await self.update(user)

    async def add_roles(
            self,
            user_id: UUID,
            role_ids: Sequence[UUID],
    ) -> models.User:
        user = await self.require_with_roles(
            user_id,
        )

        roles = await self.roles_service.require_many(
            role_ids,
        )

        existing_role_ids = {
            role.id
            for role in user.roles
        }

        user.roles.extend(
            role
            for role in roles
            if role.id not in existing_role_ids
        )

        return await self.update(user)

    async def remove_roles(
            self,
            user_id: UUID,
            role_ids: Sequence[UUID],
    ) -> models.User:
        user = await self.require_with_roles(
            user_id,
        )

        role_ids_to_remove = set(role_ids)

        user.roles = [
            role
            for role in user.roles
            if role.id not in role_ids_to_remove
        ]

        return await self.update(user)

    async def require_with_roles(
            self,
            user_id: UUID,
    ) -> models.User:
        user = await self.get_one_or_none(
            models.User.id == user_id,
            load=[
                orm.selectinload(models.User.roles),
            ],
        )

        if user is None:
            raise UserNotFound(user_id)

        return user

    async def change_password(
            self,
            *,
            user_id: UUID,
            data: user.UserPasswordUpdate,
    ) -> models.User:
        instance = await self.get(user_id)

        if not self.password_service.verify(
                data.current_password,
                instance.password_hash,
        ):
            raise InvalidCredentials()

        self.password_policy.validate(
            data.new_password,
        )

        instance.password_hash = self.password_service.hash(
            data.new_password,
        )

        return await self.update(
            instance,
            attribute_names={"password_hash"},
        )

    async def set_password(
            self,
            *,
            user_id: UUID,
            new_password: str,
    ) -> models.User:
        instance = await self.get(user_id)

        self.password_policy.validate(
            new_password,
        )

        instance.password_hash = self.password_service.hash(
            new_password,
        )

        return await self.update(
            instance,
            attribute_names={"password_hash"},
        )