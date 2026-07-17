import typing
from uuid import UUID

import fastapi
from advanced_alchemy.filters import LimitOffset, OrderBy
from fastapi import Query, Depends, Body, Path
from modern_di_fastapi import FromDI

from app.auth.current_user import CurrentUser
from app.auth.dependencies import get_current_user
from app.auth.permissions import RequirePermission, RequireAllPermissions
from app.enums.permission_code import PermissionCode
from app.enums.sort_direction import SortDirection
from app.enums.warehouse_sort import WarehouseSort
from app.models import warehouse
from fastapi import status

from app.services.warehouse import WarehousesService
from app.schemas.warehouse import (
    WarehouseUpdate,
    PaginatedWarehouse,
    Warehouse,
    WarehouseCreate,
)

ROUTER: typing.Final = fastapi.APIRouter(
    prefix="/warehouses",
    tags=["Warehouses"],
)


@ROUTER.get(
    "/by-code/{warehouse_code}",
    response_model=Warehouse,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.WAREHOUSES_READ,
            ),
        ),
    ],
)
async def get_by_code(
    warehouse_service: WarehousesService = FromDI(WarehousesService),
    warehouse_code: str = Path(...),
) -> Warehouse:
    instance = await warehouse_service.require_by_code(code=warehouse_code)
    return Warehouse.model_validate(instance)


@ROUTER.get(
    "/{warehouse_id}",
    response_model=Warehouse,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.WAREHOUSES_READ,
            ),
        ),
    ],
)
async def get(
    warehouse_service: WarehousesService = FromDI(WarehousesService),
    warehouse_id: UUID = Path(...),
) -> Warehouse:
    instance = await warehouse_service.require(warehouse_id=warehouse_id)
    return Warehouse.model_validate(instance)


@ROUTER.patch(
    "/{warehouse_id}",
    response_model=Warehouse,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.WAREHOUSES_UPDATE,
            ),
        ),
    ],
)
async def update_warehouse(
    current_user: CurrentUser = Depends(get_current_user),
    warehouse_id: UUID = Path(...),
    data: WarehouseUpdate = Body(...),
    warehouse_service: WarehousesService = FromDI(WarehousesService),
) -> Warehouse:
    updated = await warehouse_service.update_warehouse(
        warehouse_id=warehouse_id,
        data=data,
        created_by=current_user.id,
    )
    return Warehouse.model_validate(updated)


@ROUTER.delete(
    "/{warehouse_id}",
    response_model=Warehouse,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.WAREHOUSES_DELETE,
            ),
        ),
    ],
)
async def delete_warehouse(
    warehouse_id: UUID = Path(...),
    current_user: CurrentUser = Depends(get_current_user),
    warehouse_service: WarehousesService = FromDI(WarehousesService),
) -> Warehouse:
    deleted = await warehouse_service.delete_warehouse(warehouse_id=warehouse_id, created_by=current_user.id)
    return Warehouse.model_validate(deleted)


@ROUTER.get(
    "/",
    response_model=PaginatedWarehouse,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.WAREHOUSES_READ,
            ),
        ),
    ],
)
async def list_warehouses(
    warehouse_service: WarehousesService = FromDI(WarehousesService),
    sort: WarehouseSort = Query(WarehouseSort.NAME),
    direction: SortDirection = Query(SortDirection.ASC),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> PaginatedWarehouse:
    try:
        wh, total = await warehouse_service.list_and_count(
            LimitOffset(limit=limit, offset=offset),
            order_by=[
                (
                    sort.value,
                    direction is SortDirection.DESC,
                ),
            ],
        )
    except Exception as e:
        # import traceback
        #
        # traceback.print_exc()
        #
        # print(type(e))
        # print(repr(e))
        # print(e.__cause__)
        # print(e.__context__)

        raise
    return PaginatedWarehouse(
        items=[Warehouse.model_validate(x) for x in wh],
        total=total,
        limit=limit,
        offset=offset,
    )


@ROUTER.post(
    "/",
    response_model=Warehouse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.WAREHOUSES_CREATE,
            ),
        ),
    ],
)
async def create_warehouse(
    data: WarehouseCreate = Body(...),
    current_user: CurrentUser = Depends(get_current_user),
    warehouse_service: WarehousesService = FromDI(WarehousesService),
) -> Warehouse:
    instance = await warehouse_service.create_warehouse(data=data, created_by=current_user.id)
    return Warehouse.model_validate(instance)
