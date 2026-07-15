import typing
from uuid import UUID

import fastapi
from advanced_alchemy.filters import LimitOffset
from fastapi import Query, Depends
from modern_di_fastapi import FromDI
from sqlalchemy.orm import selectinload

from app import models
from app.auth.current_user import CurrentUser
from app.auth.dependencies import get_current_user
from app.auth.permissions import RequirePermission, RequireAllPermissions
from app.enums.permission_code import PermissionCode
from app.services import UsersService
from app.schemas import user
from fastapi import status


ROUTER: typing.Final = fastapi.APIRouter(
    tags=["users"],
)


# @ROUTER.get("/users/", response_model=user.PaginatedUser)
# async def list_users(
#     users_service: UsersService = FromDI(UsersService),
#     limit: int = Query(20, ge=1, le=100),
#     offset: int = Query(0, ge=0),
# ):
#
#     try:
#         users, total = await users_service.get_many_and_count(
#             LimitOffset(limit=limit, offset=offset),
#         )
#     except Exception as e:
#         import traceback
#
#         traceback.print_exc()
#
#         print(type(e))
#         print(repr(e))
#         print(e.__cause__)
#         print(e.__context__)
#
#         raise
#     print(f">>>>> {total} users")
#     return {
#         "items": user.User.from_models(users),
#         "total": total,
#         "limit": limit,
#         "offset": offset,
#     }

@ROUTER.get(
    "/users/",
    response_model=user.PaginatedUser,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.USERS_READ,
            ),
        ),
    ],
)
async def list_users(
    users_service: UsersService = FromDI(UsersService),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
)-> user.PaginatedUser:
    users, total = await users_service.get_many_and_count(
        LimitOffset(limit=limit, offset=offset),
        load=[
            selectinload(models.User.roles).selectinload(models.Role.permissions),
        ],
    )
    return user.PaginatedUser(
        items=[user.User.model_validate(u) for u in users],
        total=total,
        limit=limit,
        offset=offset,
    )

@ROUTER.get(
    "/users/{user_id}/",
    response_model=user.User,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.USERS_READ,
            ),
        ),
    ],
)
async def get_user(
    user_id: UUID,
    users_service: UsersService = FromDI(UsersService),
) -> user.User:
    instance = await users_service.require_with_permissions(user_id)
    return user.User.model_validate(instance)


@ROUTER.put(
    "/users/{user_id}/",
    response_model=user.User,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.USERS_UPDATE,
            ),
        ),
    ],
)
async def update_user(
    user_id: UUID,
    data: user.UserCreate,
    users_service: UsersService = FromDI(UsersService),
) -> user.User:
    instance = await users_service.update(data=data.model_dump(), item_id=user_id)
    return user.User.model_validate(instance)


@ROUTER.put(
    "/users/{user_id}/roles",
    response_model=user.User,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequireAllPermissions(
                PermissionCode.USERS_UPDATE,
                PermissionCode.ROLES_UPDATE,
            ),
        ),
    ],
)
async def replace_roles(
    user_id: UUID,
    data: user.UserRolesUpdate,
    users_service: UsersService = FromDI(UsersService),
):
    return await users_service.replace_roles(
        user_id,
        data.role_ids,
    )

@ROUTER.post(
    "/users/{user_id}/roles/{role_id}",
    response_model=user.User,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequireAllPermissions(
                PermissionCode.USERS_UPDATE,
                PermissionCode.ROLES_UPDATE,
            ),
        ),
    ],
)
async def add_role(
    user_id: UUID,
    role_id: UUID,
    users_service: UsersService = FromDI(UsersService),
):
    return await users_service.add_roles(
        user_id,
        [role_id],
    )

@ROUTER.post(
    "/users/{user_id}/roles",
    response_model=user.User,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequireAllPermissions(
                PermissionCode.USERS_UPDATE,
                PermissionCode.ROLES_UPDATE,
            ),
        ),
    ],
)
async def add_roles(
    user_id: UUID,
    data: user.UserRolesUpdate,
    users_service: UsersService = FromDI(UsersService),
):
    return await users_service.add_roles(
        user_id,
        data.role_ids,
    )


@ROUTER.delete(
    "/users/{user_id}/roles/{role_id}",
    response_model=user.User,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequireAllPermissions(
                PermissionCode.USERS_UPDATE,
                PermissionCode.ROLES_UPDATE,
            ),
        ),
    ],
)
async def remove_role(
    user_id: UUID,
    role_id: UUID,
    users_service: UsersService = FromDI(UsersService),
):
    return await users_service.remove_roles(
        user_id,
        [role_id],
    )

@ROUTER.post(
    "/me/password",
    response_model=user.User,
)
async def change_password(
    data: user.UserPasswordUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    users_service: UsersService = FromDI(UsersService),
):
    return await users_service.change_password(
        user_id=current_user.id,
        data=data,
    )

@ROUTER.post(
    "/users/",
    response_model=user.User,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.USERS_CREATE,
            ),
        ),
    ],
)
async def create_user(
    data: user.UserCreate,
    users_service: UsersService = FromDI(UsersService),
) -> user.User:
    instance = await users_service.create_user(data)
    return user.User.model_validate(instance)


