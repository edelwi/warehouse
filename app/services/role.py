from typing import Sequence
from typing import TYPE_CHECKING
from uuid import UUID

from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy import orm
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.exceptions.common import RoleNotFound, PermissionNotFound, EntityNotFound
from app.repositories.role import RoleRepository
from app.schemas import role
from app.services import PermissionsService

if TYPE_CHECKING:
    pass


class RolesService(SQLAlchemyAsyncRepositoryService[models.Role]):

    repository_type = RoleRepository

    def __init__(
        self,
        *,
        session,
        auto_commit: bool,
        permissions_service: PermissionsService,
    ):
        super().__init__(
            session=session,
            auto_commit=auto_commit,
        )
        self.permissions_service = permissions_service

    async def create_role(
            self,
            new_role: role.RoleCreate,
    ) -> models.Role:
        permissions = await self.permissions_service.require_many(
            ids=new_role.permission_ids,
        )

        instance = models.Role(
            name=new_role.name,
            description=new_role.description,
            permissions=list(permissions),
        )

        return await self.create(instance)

    async def update_role(
            self,
            role_id: UUID,
            new_role: role.RoleUpdate,
    ) -> models.Role:
        instance = await self.require_with_permissions(role_id)

        changes = new_role.model_dump(exclude_unset=True)

        if "name" in changes:
            instance.name = changes["name"]

        if "description" in changes:
            instance.description = changes["description"]

        if "permission_ids" in changes:
            permissions = await self.permissions_service.require_many(
                ids=changes["permission_ids"],
            )
            instance.permissions = list(permissions)

        return await self.update(instance)


    async def list_roles(self) -> Sequence[models.Role]:
        return await self.list()

    async def add_role(self, roles: list[role.RoleCreate]) -> Sequence[models.Role]:
        return await self.create_many(
            [models.Role(**_role.model_dump()) for _role in roles]
        )

    async def upsert_role(self, roles: list[role.Role]) -> Sequence[models.Role]:
        return await self.upsert_many(
            [models.Role(**_role.model_dump(exclude={"role_id"})) for _role in roles],
        )

    async def require(
        self,
        role_id: UUID,
        *,
        load: Sequence[ORMOption] | None = None,
    ) -> models.Role:
        role = await self.get_one_or_none(
            models.Role.id == role_id,
            load=load,
        )

        if role is None:
            raise RoleNotFound(role_id)

        return role

    async def require_many(
        self,
        role_ids: Sequence[UUID],
    ) -> list[models.Role]:
        if not role_ids:
            return []

        roles = await self.list(
            models.Role.id.in_(role_ids),
        )

        found = {role.id for role in roles}
        missing = set(role_ids) - found

        if missing:
            raise RoleNotFound(sorted(missing))

        mapping = {role.id: role for role in roles}

        return [mapping[role_id] for role_id in role_ids if role_id in mapping]

    async def require_with_permissions(
        self,
        role_id: UUID,
    ) -> models.Role:
        role = await self.get_one_or_none(
            models.Role.id == role_id,
            load=[
                orm.selectinload(models.Role.permissions),
            ],
        )

        if role is None:
            raise RoleNotFound(role_id)

        return role

    async def get_by_name(self, name: str) -> models.Role:
        role = await self.get_one_or_none(
            models.Role.name == name,
            load=[
                orm.selectinload(models.Role.permissions),
            ],
        )

        if role is None:
            raise EntityNotFound(name=name)

        return role

    async def replace_permissions(
        self,
        role_id: UUID,
        permission_ids: Sequence[UUID],
    ) -> models.Role:
        role = await self.require_with_permissions(
            role_id,
        )

        permissions = await self.permissions_service.require_many(
            permission_ids,
        )

        role.permissions = list(permissions)

        return await self.update(role)

    async def add_permissions(
        self,
        role_id: UUID,
        permission_ids: Sequence[UUID],
    ) -> models.Role:
        role = await self.require_with_permissions(
            role_id,
        )

        permissions = await self.permissions_service.require_many(
            permission_ids,
        )

        existing_permission_ids = {
            permission.id
            for permission in role.permissions
        }

        role.permissions.extend(
            permission
            for permission in permissions
            if permission.id not in existing_permission_ids
        )

        return await self.update(role)

    async def remove_permissions(
            self,
            role_id: UUID,
            permission_ids: Sequence[UUID],
    ) -> models.Role:
        role = await self.require_with_permissions(
            role_id,
        )

        permission_ids_to_remove = set(permission_ids)

        role.permissions = [
            permission
            for permission in role.permissions
            if permission.id not in permission_ids_to_remove
        ]

        return await self.update(role)

    async def remove_permission(
            self,
            role_id: UUID,
            permission_id: UUID,
    ) -> models.Role:
        role = await self.require_with_permissions(
            role_id,
        )

        existing_permission_ids = {x.id for x in role.permissions}
        if permission_id not in existing_permission_ids:
            raise PermissionNotFound(permission_id)

        permission_ids_to_remove = [permission_id,]
        role.permissions = [
            permission
            for permission in role.permissions
            if permission.id not in permission_ids_to_remove
        ]

        updated = await self.update(role)
        out = await self.require_with_permissions(role_id=updated.id)
        return out

