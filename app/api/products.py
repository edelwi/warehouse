import typing
from uuid import UUID

import fastapi
from fastapi import Query, Depends, Body, Path, Form, UploadFile, File
from fastapi import status
from modern_di_fastapi import FromDI
from fastapi.responses import FileResponse

from app.auth.current_user import CurrentUser
from app.auth.dependencies import get_current_user
from app.auth.permissions import RequirePermission
from app.enums.file_sort import FileSort
from app.enums.permission_code import PermissionCode
from app.enums.product_file_kind import ProductFileKind
from app.enums.product_sort import ProductSort
from app.enums.sort_direction import SortDirection
from app.exceptions.storage import FileNotFound
from app.schemas.file import PaginatedFile, File as ProductFile, FileUpdate
from app.schemas.product import (
    PaginatedProduct,
    Product,
    ProductCreate,
    ProductUpdate,
)
from app.services.file import FilesService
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
    prod, total = await products_service.list_products_with_files(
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
    instance = await products_service.create_product(
        data=data, created_by=current_user.id
    )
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
    updated = await products_service.update_product(
        product_id=product_id, data=data, created_by=current_user.id
    )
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
        product_id=product_id, created_by=current_user.id
    )
    return Product.model_validate(deleted)


@ROUTER.get(
    "/{product_id}/files",
    response_model=PaginatedFile,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_READ,
            ),
        ),
    ],
)
async def list_product_files(
    product_id: UUID = Path(...),
    files_service: FilesService = FromDI(FilesService),
    sort: FileSort = Query(FileSort.NAME),
    direction: SortDirection = Query(SortDirection.ASC),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> PaginatedFile:
    items, total = await files_service.list_for_product(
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

    return PaginatedFile(
        items=[ProductFile.model_validate(x) for x in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@ROUTER.get(
    "/{product_id}/files/{file_id}",
    response_model=ProductFile,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_READ,
            ),
        ),
    ],
)
async def get_product_file(
    product_id: UUID = Path(...),
    file_id: UUID = Path(...),
    files_service: FilesService = FromDI(FilesService),
) -> ProductFile:
    file = await files_service.require_for_product(file_id=file_id, product_id=product_id)

    return ProductFile.model_validate(file)


@ROUTER.post(
    "/{product_id}/files",
    response_model=ProductFile,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_UPDATE,
            ),
        ),
    ],
)
async def upload_product_file(
    product_id: UUID = Path(...),
    kind: ProductFileKind = Form(...),
    sort_order: int = Form(0),
    file: UploadFile = File(...),
    files_service: FilesService = FromDI(FilesService),
) -> ProductFile:
    created = await files_service.upload(
        product_id=product_id,
        kind=kind,
        file=file,
        sort_order=sort_order,
    )

    return ProductFile.model_validate(created)


@ROUTER.get(
    "/{product_id}/files/{file_id}/download",
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_READ,
            ),
        ),
    ],
)
async def download_product_file(
    product_id: UUID = Path(...),
    file_id: UUID = Path(...),
    files_service: FilesService = FromDI(FilesService),
):
    file = await files_service.require_for_product(file_id=file_id, product_id=product_id)

    path = files_service.storage_service.absolute_path(
        object_path=file.object_path,
    )

    return FileResponse(
        path=path,
        filename=file.original_name,
        media_type=file.mime_type,
    )


@ROUTER.patch(
    "/{product_id}/files/{file_id}",
    response_model=ProductFile,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_UPDATE,
            ),
        ),
    ],
)
async def update_product_file(
    data: FileUpdate,
    product_id: UUID = Path(...),
    file_id: UUID = Path(...),
    files_service: FilesService = FromDI(FilesService),
) -> ProductFile:
    updated = await files_service.update(
        item_id=file_id,
        data=data,
    )

    return ProductFile.model_validate(updated)


@ROUTER.delete(
    "/{product_id}/files/{file_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.PRODUCTS_UPDATE,
            ),
        ),
    ],
)
async def delete_product_file(
    product_id: UUID = Path(...),
    file_id: UUID = Path(...),
    files_service: FilesService = FromDI(FilesService),
) -> None:
    file = await files_service.require_for_product(file_id=file_id, product_id=product_id)

    if file.product_id != product_id:
        raise FileNotFound(id=file_id)

    await files_service.delete_file(
        file_id=file.id,
    )