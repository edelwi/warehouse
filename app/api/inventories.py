import typing
from uuid import UUID

import fastapi
from advanced_alchemy.filters import LimitOffset, OrderBy
from fastapi import Query, Depends, Body, Path
from modern_di_fastapi import FromDI

from app.auth.current_user import CurrentUser
from app.auth.dependencies import get_current_user
from app.auth.permissions import RequirePermission, RequireAllPermissions
from app.enums.inventory_sort import InventorySort
from app.enums.permission_code import PermissionCode
from app.enums.sort_direction import SortDirection
from fastapi import status

from app.schemas.inventory import PaginatedInventory, Inventory, InventoryWithDetails, InventorySummary
from app.services.inventory import InventoriesService
from app.services.product import ProductsService
from app.services.warehouse import WarehousesService

ROUTER: typing.Final = fastapi.APIRouter(
    prefix="/inventories",
    tags=["Inventories"],
)


@ROUTER.get(
    "/",
    response_model=PaginatedInventory,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.INVENTORIES_READ,
            ),
        ),
    ],
)
async def list_inventory(
    inventories_service: InventoriesService = FromDI(InventoriesService),
    warehouse_id: UUID | None = Query(None),
    product_id: UUID | None = Query(None),
    sort: InventorySort = Query(InventorySort.UPDATED),
    direction: SortDirection = Query(SortDirection.ASC),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> PaginatedInventory:
    items, total = await inventories_service.list_inventory(
        warehouse_id=warehouse_id,
        product_id=product_id,
        order_by=[
            (
                sort.value,
                direction is SortDirection.DESC,
            ),
        ],
        limit=limit,
        offset=offset,
    )

    return PaginatedInventory(
        items=[Inventory.model_validate(x) for x in items],
        total=total,
        limit=limit,
        offset=offset,
    )




@ROUTER.get(
    "/by-warehouse/{warehouse_id}",
    response_model=PaginatedInventory,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.INVENTORIES_READ,
            ),
        ),
    ],
)
async def list_inventory_by_warehouse(
    warehouse_id: UUID = Path(...),
    inventories_service: InventoriesService = FromDI(InventoriesService),
    sort: InventorySort = Query(InventorySort.UPDATED),
    direction: SortDirection = Query(SortDirection.ASC),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> PaginatedInventory:
    items, total = await inventories_service.list_by_warehouse(
        warehouse_id=warehouse_id,
        order_by=[
            (
                sort.value,
                direction is SortDirection.DESC,
            ),
        ],
        limit=limit,
        offset=offset,
    )

    return PaginatedInventory(
        items=[Inventory.model_validate(x) for x in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@ROUTER.get(
    "/by-product/{product_id}",
    response_model=PaginatedInventory,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.INVENTORIES_READ,
            ),
        ),
    ],
)
async def list_inventory_by_product(
    product_id: UUID = Path(...),
    products_service: ProductsService = FromDI(ProductsService),
    inventories_service: InventoriesService = FromDI(InventoriesService),
    sort: InventorySort = Query(InventorySort.UPDATED),
    direction: SortDirection = Query(SortDirection.ASC),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> PaginatedInventory:
    await products_service.require(product_id)

    items, total = await inventories_service.list_by_product(
        product_id=product_id,
        order_by=[
            (
                sort.value,
                direction is SortDirection.DESC,
            ),
        ],
        limit=limit,
        offset=offset,
    )

    return PaginatedInventory(
        items=[Inventory.model_validate(x) for x in items],
        total=total,
        limit=limit,
        offset=offset,
    )

@ROUTER.get(
    "/by-warehouse/{warehouse_id}/product/{product_id}",
    response_model=InventoryWithDetails,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.INVENTORIES_READ,
            ),
        ),
    ],
)
async def get_inventory_by_product(
    warehouse_id: UUID = Path(...),
    product_id: UUID = Path(...),
    inventories_service: InventoriesService = FromDI(InventoriesService),
) -> InventoryWithDetails:
    inventory = await inventories_service.require_by_product_with_details(
        warehouse_id=warehouse_id,
        product_id=product_id,
    )

    return InventoryWithDetails.model_validate(inventory)


@ROUTER.get(
    "/by-warehouse/{warehouse_id}/summary",
    response_model=InventorySummary,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.INVENTORIES_READ,
            ),
        ),
    ],
)
async def get_warehouse_inventory_summary(
    warehouse_id: UUID = Path(...),
    warehouses_service: WarehousesService = FromDI(WarehousesService),
    inventories_service: InventoriesService = FromDI(InventoriesService),
) -> InventorySummary:
    await warehouses_service.require(warehouse_id)

    return await inventories_service.warehouse_summary(
        warehouse_id=warehouse_id,
    )

@ROUTER.get(
    "/in-stock",
    response_model=PaginatedInventory,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.INVENTORIES_READ,
            ),
        ),
    ],
)
async def list_inventory_in_stock(
    inventories_service: InventoriesService = FromDI(InventoriesService),
    sort: InventorySort = Query(InventorySort.UPDATED),
    direction: SortDirection = Query(SortDirection.ASC),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> PaginatedInventory:
    items, total = await inventories_service.list_in_stock(
        order_by=[
            (
                sort.value,
                direction is SortDirection.DESC,
            ),
        ],
        limit=limit,
        offset=offset,
    )

    return PaginatedInventory(
        items=[Inventory.model_validate(x) for x in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@ROUTER.get(
    "/negative",
    response_model=PaginatedInventory,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.INVENTORIES_READ,
            ),
        ),
    ],
)
async def list_negative_inventory(
    inventories_service: InventoriesService = FromDI(InventoriesService),
    sort: InventorySort = Query(InventorySort.UPDATED),
    direction: SortDirection = Query(SortDirection.ASC),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> PaginatedInventory:
    items, total = await inventories_service.list_negative(
        order_by=[
            (
                sort.value,
                direction is SortDirection.DESC,
            ),
        ],
        limit=limit,
        offset=offset,
    )

    return PaginatedInventory(
        items=[Inventory.model_validate(x) for x in items],
        total=total,
        limit=limit,
        offset=offset,
    )

@ROUTER.get(
    "/{inventory_id}",
    response_model=InventoryWithDetails,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.INVENTORIES_READ,
            ),
        ),
    ],
)
async def get_inventory(
    inventory_id: UUID = Path(...),
    inventories_service: InventoriesService = FromDI(InventoriesService),
) -> InventoryWithDetails:
    inventory = await inventories_service.require_with_details(
        inventory_id=inventory_id,
    )
    return InventoryWithDetails.model_validate(inventory)
