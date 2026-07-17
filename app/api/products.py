import typing
from uuid import UUID

import fastapi
from fastapi import Query, Depends, Body, Path
from fastapi import status
from modern_di_fastapi import FromDI

from app.auth.current_user import CurrentUser
from app.auth.dependencies import get_current_user
from app.auth.permissions import RequirePermission
from app.enums.permission_code import PermissionCode
from app.enums.product_sort import ProductSort
from app.enums.sort_direction import SortDirection
from app.schemas.product import (
    PaginatedProduct,
    Product,
    ProductCreate,
    ProductUpdate,
)
from app.services.product import ProductsService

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
    products_service: ProductsService = FromDI(ProductsService),
    sort: ProductSort = Query(ProductSort.NAME),
    direction: SortDirection = Query(SortDirection.ASC),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> PaginatedProduct:
    prod, total = await products_service.list_products(
        order_by=[
            (
                sort.value,
                direction is SortDirection.DESC,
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
    data: ProductCreate,
    current_user: CurrentUser = Depends(get_current_user),
    products_service: ProductsService = FromDI(ProductsService),
) -> Product:
    instance = await products_service.create_product(data=data, created_by=current_user.id)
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
    products_service: ProductsService = FromDI(ProductsService),
    sku: str = Path(..., min_length=1),
):
    instance = await products_service.require_by_sku(sku=sku)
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
    products_service: ProductsService = FromDI(ProductsService),
    barcode: str = Path(..., min_length=5),
):
    instance = await products_service.require_by_barcode(barcode=barcode)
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
    products_service: ProductsService = FromDI(ProductsService),
    product_id: UUID = Path(...),
):
    instance = await products_service.require(product_id=product_id)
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
    products_service: ProductsService = FromDI(ProductsService),
    data: ProductUpdate = Body(...),
    product_id: UUID = Path(...),
    current_user: CurrentUser = Depends(get_current_user),
) -> Product:
    updated = await products_service.update_product(product_id=product_id, data=data, created_by=current_user.id)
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
    current_user: CurrentUser = Depends(get_current_user),
    products_service: ProductsService = FromDI(ProductsService),
    product_id: UUID = Path(...),
) -> Product:
    deleted = await products_service.delete_product(
        product_id=product_id,
        created_by=current_user.id
    )
    return Product.model_validate(deleted)
