import typing
from uuid import UUID

import fastapi
from modern_di_fastapi import FromDI
from sqlalchemy import orm

from app import models
from app.auth.current_user import CurrentUser
from app.auth.dependencies import get_current_user
from app.auth.permissions import RequirePermission
from app.enums.permission_code import PermissionCode
from app.schemas.stock_movement import StockMovementWithDetails, StockMovement, StockMovementCreate, \
    PaginatedStockMovement
from fastapi import status, Depends, Path, Query

from app.services.stock_movement import StockMovementsService

ROUTER: typing.Final = fastapi.APIRouter(
    prefix="/stock-movements",
    tags=["Stock Movements"],
)

@ROUTER.get(
    "/{movement_id}",
    response_model=StockMovementWithDetails,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.STOCK_MOVEMENTS_READ,
            ),
        ),
    ],
)
async def get_stock_movement(
    movement_id: UUID = Path(...),
    stock_movements_service: StockMovementsService = FromDI(StockMovementsService),
) -> StockMovementWithDetails:
    movement = await stock_movements_service.require_with_details(
        id=movement_id,
    )
    return StockMovementWithDetails.model_validate(movement)


@ROUTER.get(
    "/product/{product_id}",
    response_model=PaginatedStockMovement,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.STOCK_MOVEMENTS_READ,
            ),
        ),
    ],
)
async def list_product_movements(
    product_id: UUID = Path(...),
    warehouse_id: UUID | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    stock_movements_service: StockMovementsService = FromDI(StockMovementsService),
) -> PaginatedStockMovement:
    items, total = await stock_movements_service.list_for_product_with_details(
        product_id=product_id,
        warehouse_id=warehouse_id,
        limit=limit,
        offset=offset,
    )

    return PaginatedStockMovement(
        items=[
            StockMovementWithDetails.model_validate(x)
            for x in items
        ],
        total=total,
        limit=limit,
        offset=offset,
    )


@ROUTER.get(
    "/warehouse/{warehouse_id}",
    response_model=PaginatedStockMovement,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.STOCK_MOVEMENTS_READ,
            ),
        ),
    ],
)
async def list_warehouse_movements(
    warehouse_id: UUID = Path(...),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    stock_movements_service: StockMovementsService = FromDI(StockMovementsService),
) -> PaginatedStockMovement:
    items, total = await stock_movements_service.list_for_warehouse_with_details(
        warehouse_id=warehouse_id,
        limit=limit,
        offset=offset,
    )

    return PaginatedStockMovement(
        items=[
            StockMovementWithDetails.model_validate(x)
            for x in items
        ],
        total=total,
        limit=limit,
        offset=offset,
    )


@ROUTER.post(
    "/receipt",
    response_model=StockMovement,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.STOCK_MOVEMENTS_RECEIPT,
            ),
        ),
    ],
)
async def receipt(
    data: StockMovementCreate,
    current_user: CurrentUser = Depends(get_current_user),
    stock_movements_service: StockMovementsService = FromDI(StockMovementsService),
) -> StockMovement:
    movement = await stock_movements_service.receipt(
        record=data,
        created_by=current_user.id,
    )
    return StockMovement.model_validate(movement)


@ROUTER.post(
    "/issue",
    response_model=StockMovement,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.STOCK_MOVEMENTS_ISSUE,
            ),
        ),
    ],
)
async def issue(
    data: StockMovementCreate,
    current_user: CurrentUser = Depends(get_current_user),
    stock_movements_service: StockMovementsService = FromDI(StockMovementsService),
) -> StockMovement:
    movement = await stock_movements_service.issue(
        record=data,
        created_by=current_user.id,
    )

    return StockMovement.model_validate(movement)