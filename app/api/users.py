import typing
from uuid import UUID

import fastapi
from fastapi import Query
from modern_di_fastapi import FromDI

from app import schemas
from app.repositories import UsersRepository
from app.schemas import user

ROUTER: typing.Final = fastapi.APIRouter(
    tags=["users"],
)


@ROUTER.get("/users/", response_model=user.PaginatedUser)
async def list_users(
    users_repository: UsersRepository = FromDI(UsersRepository),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    # users, total = await users_repository.list_users_paged(
    #     limit=limit,
    #     offset=offset,
    # )
    #
    # return {
    #     "items": user.User.from_models(users),
    #     "total": total,
    #     "limit": limit,
    #     "offset": offset,
    # }
    users = await users_repository.get_many(
        limit=limit,
        offset=offset,
    )
    print(f">>>>> {len(users)} users")
    return {
        "items": user.User.from_models(users),
        "total": len(users),
        "limit": limit,
        "offset": offset,
    }


@ROUTER.get("/users/{user_id}/")
async def get_user(
    user_id: UUID,
    users_repository: UsersRepository = FromDI(UsersRepository),
) -> user.User:
    instance = await users_repository.fetch(user_id)
    return user.User.model_validate(instance)


@ROUTER.put("/users/{user_id}/")
async def update_user(
    user_id: UUID,
    data: user.UserCreate,
    users_repository: UsersRepository = FromDI(UsersRepository),
) -> user.User:
    instance = await users_repository.update(data=data.model_dump(), item_id=user_id)
    return user.User.model_validate(instance)


@ROUTER.post("/users/")
async def create_user(
    data: user.UserCreate,
    users_repository: UsersRepository = FromDI(UsersRepository),
) -> user.User:
    instance = await users_repository.create(data.model_dump())
    return user.User.model_validate(instance)
