from __future__ import annotations
import datetime
from uuid import UUID

from app.schemas import Base, Collection
from pydantic import ConfigDict

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.schemas.inventory import Inventory


class WarehouseBase(Base):
    code: str
    name: str
    description: str | None = None
    is_active: bool = True

    model_config = ConfigDict(from_attributes=True)


class WarehouseCreate(WarehouseBase):
    pass


class WarehouseUpdate(Base):
    code: str | None = None
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None


class Warehouse(WarehouseBase):
    id: UUID
    is_active: bool

    created_at: datetime.datetime
    updated_at: datetime.datetime | None


# class WarehouseWithDetails(Warehouse):
#     inventory: list["Inventory"]


class Warehouses(Collection[Warehouse]):
    pass


class PaginatedWarehouse(Base):
    items: list[Warehouse]
    total: int
    limit: int
    offset: int

# WarehouseWithDetails.model_rebuild()