from __future__ import annotations
import datetime
from decimal import Decimal
from uuid import UUID
from app.schemas import Base, Collection
from pydantic import ConfigDict


from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.schemas.warehouse import Warehouse
    from app.schemas.product import Product


class InventoryBase(Base):
    warehouse_id: UUID
    product_id: UUID

    quantity: Decimal
    reserved: Decimal = Decimal("0")

    model_config = ConfigDict(from_attributes=True)


class InventoryCreate(InventoryBase):
    pass

class Inventory(InventoryBase):
    id: UUID

    created_at: datetime.datetime
    updated_at: datetime.datetime | None




class InventoryWithDetails(Inventory):
    warehouse: "Warehouse"
    product: "Product"

class InventoryWithAvailability(InventoryWithDetails):
    available: Decimal


class Inventories(Collection[Inventory]):
    pass

class InventoryReceive(Base):
    warehouse_id: UUID
    product_id: UUID
    quantity: Decimal
    comment: str | None = None

class InventoryIssue(Base):
    warehouse_id: UUID
    product_id: UUID
    quantity: Decimal
    comment: str | None = None

class InventoryReserve(Base):
    warehouse_id: UUID
    product_id: UUID
    quantity: Decimal

class InventoryTransfer(Base):
    from_warehouse_id: UUID
    to_warehouse_id: UUID
    product_id: UUID
    quantity: Decimal
    comment: str | None = None


class PaginatedInventory(Base):
    items: list[Inventory]
    total: int
    limit: int
    offset: int


InventoryWithDetails.model_rebuild()