import typing
from uuid import UUID

import fastapi
from advanced_alchemy.filters import LimitOffset, OrderBy
from advanced_alchemy.repository import OrderingPair
from advanced_alchemy.utils.sync_tools import await_
from fastapi import Query, Depends, Body, Path
from modern_di_fastapi import FromDI
from sqlalchemy import orm

from app.auth.permissions import RequirePermission, RequireAllPermissions
from app.enums.permission_code import PermissionCode
from app.enums.product_sort import ProductSort
from app.enums.sort_direction import SortDirection
from app.models import warehouse
from fastapi import status

from app.schemas.product import (
    PaginatedProduct,
    Products,
    Product,
    ProductCreate,
    ProductUpdate,
)
from app.services.product import ProductsService
from app.services.warehouse import WarehousesService
from app.schemas.warehouse import (
    WarehouseUpdate,
    PaginatedWarehouse,
    Warehouse,
    WarehouseCreate,
)

ROUTER: typing.Final = fastapi.APIRouter(
    prefix="/products",
    tags=["Products"],
)


@ROUTER.get(
    "/",
    response_model=PaginatedProduct,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_READ,
            ),
        ),
    ],
)
async def list_products(
    product_service: ProductsService,
    sort: ProductSort = Query(ProductSort.NAME),
    direction: SortDirection = Query(SortDirection.ASC),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> PaginatedProduct:
    prod, total = await product_service.list_products(
        order_by=[
            OrderBy(
                field_name=sort.value,
                desc=direction is SortDirection.DESC,
            ),
        ],
        limit=limit,
        offset=offset,
    )
    return PaginatedProduct(
        items=[Product.model_validate(x) for x in prod],
        total=total,
        limit=limit,
        offset=offset,
    )


@ROUTER.post(
    "/",
    response_model=Product,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_CREATE,
            ),
        ),
    ],
)
async def create_product(
    product_service: ProductsService,
    data: ProductCreate,
) -> Product:
    instance = await product_service.create_product(data=data)
    return Product.model_validate(instance)


@ROUTER.get(
    "/by-sku/{sku}",
    response_model=Product,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_READ,
            ),
        ),
    ],
)
async def get_product_by_sku(
    product_service: ProductsService,
    sku: str = Path(..., min_length=1),
):
    instance = await product_service.require_by_sku(sku=sku)
    return Product.model_validate(instance)


@ROUTER.get(
    "/by-barcode/{barcode}",
    response_model=Product,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_READ,
            ),
        ),
    ],
)
async def get_product_by_barcode(
    product_service: ProductsService,
    barcode: str = Path(..., min_length=5),
):
    instance = await product_service.require_by_barcode(barcode=barcode)
    return Product.model_validate(instance)


@ROUTER.get(
    "/{product_id}",
    response_model=Product,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_READ,
            ),
        ),
    ],
)
async def get_product(
    product_service: ProductsService,
    product_id: UUID = Path(...),
):
    instance = await product_service.require(product_id=product_id)
    return Product.model_validate(instance)


@ROUTER.patch(
    "/{product_id}",
    response_model=Product,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_UPDATE,
            ),
        ),
    ],
)
async def update_product(
    product_service: ProductsService,
    data: ProductUpdate = Body(...),
    product_id: UUID = Path(...),
) -> Product:
    updated = await product_service.update_product(product_id=product_id, data=data)
    return Product.model_validate(updated)


@ROUTER.delete(
    "/{product_id}",
    response_model=Product,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_DELETE,
            ),
        ),
    ],
)
async def delete_product(
    product_service: ProductsService,
    product_id: UUID = Path(...),
) -> Product:
    deleted = await product_service.delete_product(
        product_id=product_id
    )
    return Product.model_validate(deleted)
