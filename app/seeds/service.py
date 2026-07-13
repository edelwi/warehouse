from __future__ import annotations

from app.seeds.data import ROLES
from app.seeds.settings import SeedSettings
from app.schemas.permission import PermissionCode
from app.schemas.role import RoleCode
from app.schemas import permission
from app.schemas import role
from app.schemas import user

from app.services.permissions import PermissionsService
from app.services.roles import RolesService
from app.services.users import UsersService


class SeedService:
    def __init__(
        self,
        *,
        settings: SeedSettings,
        users_service: UsersService,
        roles_service: RolesService,
        permissions_service: PermissionsService,
    ):
        self.settings = settings
        self.users_service = users_service
        self.roles_service = roles_service
        self.permissions_service = permissions_service

    async def seed_all(self) -> None:
        if not self.settings.enabled:
            return

        await self.seed_permissions()
        await self.seed_roles()
        await self.seed_admin()

        if self.settings.create_operator:
            await self.seed_operator()

    async def seed_permissions(
            self,
    ) -> None:
        for code in PermissionCode:
            permission = await self.permissions_service.get_by_code(
                code,
            )

            if permission is None:
                await self.permissions_service.create_permission(
                    permission.PermissionCreate(
                        code=code,
                        name=code.label,
                        description=code.description,
                    ),
                )
                continue

            changed = False

            if permission.name != code.label:
                permission.name = code.label
                changed = True

            if permission.description != code.description:
                permission.description = code.description
                changed = True

            if changed:
                await self.permissions_service.update(
                    permission,
                )

    async def seed_roles(
            self,
    ) -> None:
        for code, data in ROLES.items():
            role = await self.roles_service.get_by_code(
                code,
            )

            if role is None:
                role = await self.roles_service.create_role(
                    role.RoleCreate(
                        code=code,
                        name=data["name"],
                    ),
                )
            elif role.name != data["name"]:
                role.name = data["name"]
                role = await self.roles_service.update(
                    role,
                )

            permissions = await self.permissions_service.get_many_by_codes(
                data["permissions"],
            )

            await self.roles_service.replace_permissions(
                role.id,
                [
                    permission.id
                    for permission in permissions
                ],
            )

    async def seed_admin(self) -> None:
        await self._seed_user(
            email=self.settings.admin_email,
            password=self.settings.admin_password,
            first_name=self.settings.admin_first_name,
            last_name=self.settings.admin_last_name,
            role_code=RoleCode.ADMIN,
            update_password=self.settings.update_admin_password,
        )

    async def seed_operator(self) -> None:
        await self._seed_user(
            email=self.settings.operator_email,
            password=self.settings.operator_password,
            first_name=self.settings.operator_first_name,
            last_name=self.settings.operator_last_name,
            role_code=RoleCode.OPERATOR,
            update_password=True,
        )

    async def _seed_user(
            self,
            *,
            email: str,
            password: str,
            first_name: str,
            last_name: str,
            role_code: RoleCode,
            update_password: bool,
    ) -> None:
        role = await self.roles_service.get_by_code(
            role_code,
        )

        if role is None:
            raise RuntimeError(
                f"Role '{role_code}' has not been seeded.",
            )

        existing = await self.users_service.get_by_email(
            email,
        )

        if existing is None:
            await self.users_service.create_user(
                user.UserCreate(
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                    password=password,
                    role_ids=[role.id],
                ),
            )
            return

        changed = False

        if existing.first_name != first_name:
            existing.first_name = first_name
            changed = True

        if existing.last_name != last_name:
            existing.last_name = last_name
            changed = True

        if not existing.is_active:
            existing.is_active = True
            changed = True

        if changed:
            existing = await self.users_service.update(
                existing,
            )

        await self.users_service.replace_roles(
            existing.id,
            [role.id],
        )

        if update_password:
            await self.users_service.change_password(
                existing.id,
                password,
            )