from typing import Sequence
from uuid import UUID

from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.repositories.permission import PermissionRepository
from app.schemas import permission
from app.exceptions.common import PermissionNotFound


class PermissionsService(SQLAlchemyAsyncRepositoryService[models.Permission]):

    repository_type = PermissionRepository

    async def create_permission(
        self,
        data: permission.PermissionCreate,
    ) -> models.Permission:
        return await self.create(
            models.Permission(**data.model_dump())
        )

    # async def update_permission(
    #     self,
    #     permission_id: UUID,
    #     data: permission.PermissionUpdate,
    # ) -> models.Permission:
    #     instance = await self.get(permission_id)
    #
    #     for key, value in data.model_dump(exclude_unset=True).items():
    #         setattr(instance, key, value)
    #
    #     return await self.update(instance)

    async def update_permission(
            self,
            permission_id: UUID,
            new_permission: permission.PermissionUpdate,
    ) -> models.Permission:
        instance = await self.require(
            permission_id,
        )

        changes = new_permission.model_dump(exclude_unset=True)

        if "description" in changes:
            instance.description = changes["description"]

        return await self.update(instance)

    async def delete_permission(
        self,
        permission_id: UUID,
    ) -> None:
        await self.delete(permission_id)

    async def list_permissions(
        self,
    ) -> Sequence[models.Permission]:
        return await self.list()

    async def get_permission(
        self,
        permission_id: UUID,
    ) -> models.Permission:
        return await self.get(permission_id)

    async def get_by_code(
        self,
        code: str,
    ) -> models.Permission | None:
        return await self.get_one_or_none(code=code)

    async def exists_by_code(
            self,
            code: str,
    ) -> bool:
        return await self.repository.exists(code=code)

    async def get_many_by_codes(
            self,
            codes: Sequence[str],
    ) -> list[models.Permission]:
        if not codes:
            return []

        permissions = await self.list(
            models.Permission.code.in_(codes),
        )

        mapping = {
            permission.code: permission
            for permission in permissions
        }

        return [
            mapping[code]
            for code in codes
            if code in mapping
        ]

    async def require_codes(
            self,
            codes: Sequence[str],
    ) -> list[models.Permission]:
        permissions = await self.get_many_by_codes(codes)

        found = {permission.code for permission in permissions}
        missing = set(codes) - found

        if missing:
            raise PermissionNotFound(sorted(missing))

        return permissions

    async def get_many_by_ids(
        self,
        ids: Sequence[UUID],
    ) -> list[models.Permission]:
        if not ids:
            return []

        permissions = await self.list(
            models.Permission.id.in_(ids),
        )

        mapping = {
            permission.id: permission
            for permission in permissions
        }

        return [
            mapping[permission_id]
            for permission_id in ids
            if permission_id in mapping
        ]

    async def require_many(
        self,
        ids: Sequence[UUID],
    ) -> list[models.Permission]:
        permissions = await self.get_many_by_ids(ids)

        found = {permission.id for permission in permissions}
        missing = set(ids) - found

        if missing:
            raise PermissionNotFound(sorted(missing))

        return permissions

    async def require(
            self,
            permission_id: UUID,
            *,
            load: Sequence[ORMOption] | None = None,
    ) -> models.Permission:
        permission = await self.get_one_or_none(
            models.Permission.id == permission_id,
            load=load,
        )

        if permission is None:
            raise PermissionNotFound(permission_id)

        return permission