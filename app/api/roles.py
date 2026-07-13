import typing
from uuid import UUID

import fastapi
from advanced_alchemy.filters import LimitOffset
from fastapi import Query, Depends
from modern_di_fastapi import FromDI

from app.auth.permissions import RequirePermission
from app.enums.permission_code import PermissionCode
from app.services import RolesService
from app.schemas import role
from fastapi import status


ROUTER: typing.Final = fastapi.APIRouter(
    tags=["roles"],
)


@ROUTER.get(
    "/roles/",
    response_model=role.PaginatedRole,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.ROLES_READ,
            ),
        ),
    ],
)
async def list_roles(
    roles_service: RolesService = FromDI(RolesService),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> role.PaginatedRole:
    roles, total = await roles_service.get_many_and_count(
        LimitOffset(limit=limit, offset=offset),
    )
    return role.PaginatedRole(
        items=[role.RoleBrief.model_validate(r) for r in roles],
        total=total,
        limit=limit,
        offset=offset,
    )


@ROUTER.get(
    "/roles/{role_id}/",
    response_model=role.Role,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.ROLES_READ,
            ),
        ),
    ],
)
async def get_role(
    role_id: int,
    roles_service: RolesService = FromDI(RolesService),
) -> role.Role:
    instance = await roles_service.fetch_with_cards(role_id)
    return role.Role.model_validate(instance)


@ROUTER.put(
    "/roles/{role_id}/",
    response_model=role.Role,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.ROLES_UPDATE,
            ),
        ),
    ],
)
async def update_role(
    role_id: int,
    data: role.RoleCreate,
    roles_service: RolesService = FromDI(RolesService),
) -> role.Role:
    instance = await roles_service.update(data=data.model_dump(), item_id=role_id)
    return role.Role.model_validate(instance)


@ROUTER.put(
    "/roles/{role_id}/permissions",
    response_model=role.Role,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.ROLES_UPDATE,
            ),
        ),
    ]
)
async def replace_permissions(
    role_id: UUID,
    data: role.RolePermissionsUpdate,
    roles_service: RolesService = FromDI(RolesService),
):
    return await roles_service.replace_permissions(
        role_id,
        data.permission_ids,
    )


@ROUTER.post(
    "/roles/{role_id}/permissions",
    response_model=role.Role,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.ROLES_UPDATE,
            ),
        ),
    ],
)
async def add_permissions(
    role_id: UUID,
    data: role.RolePermissionsUpdate,
    roles_service: RolesService = FromDI(RolesService),
):
    return await roles_service.add_permissions(
        role_id,
        data.permission_ids,
    )


@ROUTER.delete(
    "/roles/{role_id}/permissions/{permission_id}",
    response_model=role.Role,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.ROLES_UPDATE,
            ),
        ),
    ],
)
async def remove_permission(
    role_id: UUID,
    permission_id: UUID,
    roles_service: RolesService = FromDI(RolesService),
):
    return await roles_service.remove_permissions(
        role_id,
        [permission_id],
    )


@ROUTER.post(
    "/roles/",
    response_model=role.Role,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.ROLES_CREATE,
            ),
        ),
    ],
)
async def create_role(
    data: role.RoleCreate,
    roles_service: RolesService = FromDI(RolesService),
) -> role.Role:
    instance = await roles_service.create(data.model_dump())
    return role.Role.model_validate(instance)
