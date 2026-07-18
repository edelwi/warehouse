from __future__ import annotations
import datetime
from decimal import Decimal
from uuid import UUID

from app.enums.stock_movement_operation import StockMovementOperation
from app.schemas import Base, Collection
from pydantic import ConfigDict, Field

from app.schemas.product import Product
from app.schemas.user import User, UserBrief
from app.schemas.warehouse import Warehouse
from typing import Annotated

PositiveQuantity = Annotated[
    Decimal,
    Field(gt=0),
]

class StockMovementBase(Base):
    warehouse_id: UUID
    product_id: UUID
    operation: StockMovementOperation
    quantity: PositiveQuantity
    comment: str | None = None

    model_config = ConfigDict(from_attributes=True)


# class StockMovementCreate(StockMovementBase):
#     created_by: UUID

class StockMovementCreate(Base):
    warehouse_id: UUID
    product_id: UUID
    quantity: PositiveQuantity
    comment: str | None = None

    model_config = ConfigDict(from_attributes=True)


class StockMovement(StockMovementBase):
    id: UUID
    created_by: UUID

    created_at: datetime.datetime
    updated_at: datetime.datetime | None


class StockMovements(Collection[StockMovement]):
    pass


class StockMovementWithDetails(StockMovement):
    warehouse: Warehouse
    product: Product
    created_by_user: UserBrief


class PaginatedStockMovement(Base):
    items: list[StockMovement]
    total: int
    limit: int
    offset: int
