from typing import Sequence
from typing import TYPE_CHECKING
from uuid import UUID

from advanced_alchemy.filters import LimitOffset
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy import orm
from sqlalchemy.orm.interfaces import ORMOption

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
        self.session = session
        self.roles_service = roles_service
        self.password_service = password_service
        self.password_policy = password_policy

    async def _set_password(
        self,
        instance: models.User,
        password: str,
    ) -> models.User:
        self.password_policy.validate(password)

        instance.password_hash = self.password_service.hash(password)

        return await self.update(
            instance,
            attribute_names={"password_hash"},
        )

    async def get_by_email(
        self,
        email: str,
    ) -> models.User | None:
        import sqlalchemy as sa
        print("========== USERS SERVICE ==========")
        print("service:", id(self))
        print("session:", id(self.session))
        print("bind:", id(self.session.bind))
        result = await self.session.execute(
            sa.select(models.User).where(
                models.User.email == email,
            )
        )

        user = result.scalar_one_or_none()

        print("FOUND USER:", user)
        return await self.repository.get_by_email(email)

    async def require_with_permissions(
        self,
        user_id: UUID,
    ) -> models.User:
        _user = await self.repository.require_with_permissions(
            user_id,
        )
        if _user is None:
            raise UserNotFound(user_id)
        return _user

    async def list_users(self) -> Sequence[models.User]:
        return await self.list()

    async def list_users_paged(
        self,
        *,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[Sequence[models.User], int]:
        return await self.get_many_and_count(
            LimitOffset(limit=limit, offset=offset),
        )

    async def create_user(
        self,
        new_user: user.UserCreate,
    ) -> models.User:
        self.password_policy.validate(
            new_user.password,
        )
        roles = await self.roles_service.require_many(
            role_ids=new_user.role_ids,
        )

        instance = models.User(
            **new_user.model_dump(
                exclude={
                    "password",
                    "role_ids",
                }
            ),
            password_hash=self.password_service.hash(
                new_user.password,
            ),
            roles=list(roles),
        )

        created = await self.create(instance)

        return await self.require_with_permissions(
            created.id,
        )

    async def require(
            self,
            user_id: UUID,
            *,
            load: Sequence[ORMOption] | None = None,
    ) -> models.User:
        user = await self.get_one_or_none(
            models.User.id == user_id,
            load=load,
        )

        if user is None:
            raise UserNotFound(user_id)

        return user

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

        await self.update(user)
        return await self.require_with_permissions(user.id)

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

        existing_role_ids = {role.id for role in user.roles}

        user.roles.extend(role for role in roles if role.id not in existing_role_ids)

        await self.update(user)
        return await self.require_with_permissions(user.id)

    async def remove_roles(
        self,
        user_id: UUID,
        role_ids: Sequence[UUID],
    ) -> models.User:
        user = await self.require_with_roles(
            user_id,
        )

        role_ids_to_remove = set(role_ids)

        user.roles = [role for role in user.roles if role.id not in role_ids_to_remove]

        await self.update(user)
        return await self.require_with_permissions(user.id)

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
        instance = await self.require(user_id)

        if not self.password_service.verify(
            data.current_password,
            instance.password_hash,
        ):
            raise InvalidCredentials()

        return await self._set_password(
            instance,
            data.new_password,
        )

    async def set_password(
        self,
        *,
        user_id: UUID,
        new_password: str,
    ) -> models.User:
        instance = await self.require(user_id)
        return await self._set_password(instance, new_password)
