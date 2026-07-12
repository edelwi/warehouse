import typing

import fastapi
from advanced_alchemy.filters import LimitOffset
from fastapi import Query
from modern_di_fastapi import FromDI

from app.services import RolesService
from app.schemas import role

ROUTER: typing.Final = fastapi.APIRouter(
    tags=["roles"],
)


@ROUTER.get("/roles/", response_model=role.PaginatedRole)
async def list_roles(
    roles_service: RolesService = FromDI(RolesService),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> role.PaginatedRole:
    roles, total = await roles_service.get_many_and_count(
        LimitOffset(limit=limit, offset=offset),
    )
    return role.PaginatedRole(
        items=[role.Role.model_validate(r) for r in roles],
        total=total,
        limit=limit,
        offset=offset,
    )

@ROUTER.get("/roles/{role_id}/")
async def get_role(
    role_id: int,
    roles_service: RolesService = FromDI(RolesService),
) -> role.Role:
    instance = await roles_service.fetch_with_cards(role_id)
    return role.Role.model_validate(instance)


@ROUTER.put("/roles/{role_id}/")
async def update_role(
    role_id: int,
    data: role.RoleCreate,
    roles_service: RolesService = FromDI(RolesService),
) -> role.Role:
    instance = await roles_service.update(data=data.model_dump(), item_id=role_id)
    return role.Role.model_validate(instance)


@ROUTER.post("/roles/")
async def create_role(
    data: role.RoleCreate,
    roles_service: RolesService = FromDI(RolesService),
) -> role.Role:
    instance = await roles_service.create(data.model_dump())
    return role.Role.model_validate(instance)
