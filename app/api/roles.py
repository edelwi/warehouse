import typing

import fastapi
from modern_di_fastapi import FromDI

from app import schemas
from app.repositories import RolesRepository
from app.schemas import role

ROUTER: typing.Final = fastapi.APIRouter(
    tags=["roles"],
)


@ROUTER.get("/roles/")
async def list_roles(
    roles_repository: RolesRepository = FromDI(RolesRepository),
) -> role.Roles:
    objects = await roles_repository.get_many()
    return role.Roles.from_models(objects)


@ROUTER.get("/roles/{role_id}/")
async def get_role(
    role_id: int,
    roles_repository: RolesRepository = FromDI(RolesRepository),
) -> role.Role:
    instance = await roles_repository.fetch_with_cards(role_id)
    return role.Role.model_validate(instance)


@ROUTER.put("/roles/{role_id}/")
async def update_role(
    role_id: int,
    data: role.RoleCreate,
    roles_repository: RolesRepository = FromDI(RolesRepository),
) -> role.Role:
    instance = await roles_repository.update(data=data.model_dump(), item_id=role_id)
    return role.Role.model_validate(instance)


@ROUTER.post("/roles/")
async def create_role(
    data: role.RoleCreate,
    roles_repository: RolesRepository = FromDI(RolesRepository),
) -> role.Role:
    instance = await roles_repository.create(data.model_dump())
    return role.Role.model_validate(instance)
