import typing
from uuid import UUID

import fastapi
from advanced_alchemy.filters import LimitOffset
from fastapi import Query
from modern_di_fastapi import FromDI
from sqlalchemy.orm import selectinload

from app import models
from app.services import UsersService
from app.schemas import user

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

@ROUTER.get("/users/", response_model=user.PaginatedUser)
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

@ROUTER.get("/users/{user_id}/")
async def get_user(
    user_id: UUID,
    users_service: UsersService = FromDI(UsersService),
) -> user.User:
    instance = await users_service.fetch(user_id)
    return user.User.model_validate(instance)


@ROUTER.put("/users/{user_id}/")
async def update_user(
    user_id: UUID,
    data: user.UserCreate,
    users_service: UsersService = FromDI(UsersService),
) -> user.User:
    instance = await users_service.update(data=data.model_dump(), item_id=user_id)
    return user.User.model_validate(instance)


@ROUTER.post("/users/")
async def create_user(
    data: user.UserCreate,
    users_service: UsersService = FromDI(UsersService),
) -> user.User:
    instance = await users_service.create_user(data)
    return user.User.model_validate(instance)
