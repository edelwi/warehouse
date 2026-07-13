import typing
from uuid import UUID

import fastapi
from advanced_alchemy.filters import LimitOffset
from fastapi import Query, Depends
from modern_di_fastapi import FromDI
from fastapi import status

from app.auth.permissions import RequirePermission
from app.enums.permission_code import PermissionCode
from app.schemas import permission
from app.services import PermissionsService

ROUTER: typing.Final = fastapi.APIRouter(
    tags=["permissions"],
)

@ROUTER.get(
    "/permissions/",
    response_model=permission.PaginatedPermission,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PERMISSIONS_READ,
            ),
        ),
    ],
)
async def list_permissions(
    permissions_service: PermissionsService = FromDI(PermissionsService),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> permission.PaginatedPermission:
    permissions, total = await permissions_service.get_many_and_count(
        LimitOffset(limit=limit, offset=offset),
    )

    return permission.PaginatedPermission(
        items=[
            permission.Permission.model_validate(p)
            for p in permissions
        ],
        total=total,
        limit=limit,
        offset=offset,
    )

@ROUTER.get(
    "/permissions/{permission_id}",
    response_model=permission.Permission,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PERMISSIONS_READ,
            ),
        ),
    ],
)
async def get_permission(
    permission_id: UUID,
    permissions_service: PermissionsService = FromDI(PermissionsService),
) -> permission.Permission:
    instance = await permissions_service.get(permission_id)

    return permission.Permission.model_validate(instance)

@ROUTER.post(
    "/permissions/",
    response_model=permission.Permission,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PERMISSIONS_CREATE,
            ),
        ),
    ],
)
async def create_permission(
    data: permission.PermissionCreate,
    permissions_service: PermissionsService = FromDI(PermissionsService),
) -> permission.Permission:
    instance = await permissions_service.create_permission(data)

    return permission.Permission.model_validate(instance)

@ROUTER.patch(
    "/permissions/{permission_id}",
    response_model=permission.Permission,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PERMISSIONS_UPDATE,
            ),
        ),
    ],
)
async def update_permission(
    permission_id: UUID,
    data: permission.PermissionUpdate,
    permissions_service: PermissionsService = FromDI(PermissionsService),
) -> permission.Permission:
    instance = await permissions_service.update_permission(
        permission_id,
        data,
    )

    return permission.Permission.model_validate(instance)


@ROUTER.delete(
    "/permissions/{permission_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PERMISSIONS_DELETE,
            ),
        ),
    ],
)
async def delete_permission(
    permission_id: UUID,
    permissions_service: PermissionsService = FromDI(PermissionsService),
) -> None:
    await permissions_service.delete(permission_id)

@ROUTER.get(
    "/permissions/by-code/{code}",
    response_model=permission.Permission,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PERMISSIONS_READ,
            ),
        ),
    ],
)
async def get_permission_by_code(
    code: str,
    permissions_service: PermissionsService = FromDI(PermissionsService),
) -> permission.Permission:
    instance = await permissions_service.get_one(
        code=code,
    )

    return permission.Permission.model_validate(instance)