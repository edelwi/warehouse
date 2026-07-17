from decimal import Decimal
from typing import TYPE_CHECKING, Sequence
from uuid import UUID

from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy import orm
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.exceptions.common import InventoryNotFound

from app.exceptions.stock import InsufficientInventory
from app.repositories.inventory import InventoryRepository
from app.services import DECIMAL_ZERO

if TYPE_CHECKING:
    pass


class InventoriesService(SQLAlchemyAsyncRepositoryService[models.Inventory]):

    repository_type = InventoryRepository

    # def __init__(
    #     self,
    #     *,
    #     session,
    #     auto_commit: bool,
    #     warehouses_service: WarehousesService,
    #     products_service: ProductsService,
    #     # stock_movements_service: StockMovementsService,
    # ):
    #     super().__init__(
    #         session=session,
    #         auto_commit=auto_commit,
    #     )
    #     self.warehouses_service = warehouses_service
    #     self.products_service = products_service
    #     # self.stock_movements_service = stock_movements_service

    async def require(
            self,
            warehouse_id: UUID,
            product_id: UUID,
            *,
            load: Sequence[ORMOption] | None = None,
    ) -> models.Inventory:
        return await self.repository.require_by_product(
            warehouse_id,
            product_id,
            load=load,
        )

    async def get_or_create(
            self,
            warehouse_id: UUID,
            product_id: UUID,
            *,
            load: Sequence[ORMOption] | None = None,
    ) -> models.Inventory:
        try:
            inventory = await self.repository.require_by_product(
                warehouse_id=warehouse_id,
                product_id=product_id,
                load=load,
            )
        except InventoryNotFound:
            inventory = None

        if inventory is not None:
            return inventory

        return await self.create(
            models.Inventory(
                warehouse_id=warehouse_id,
                product_id=product_id,
                quantity=DECIMAL_ZERO,
                reserved=DECIMAL_ZERO,
            )
        )

    async def increase(
            self,
            warehouse_id: UUID,
            product_id: UUID,
            quantity: Decimal,
    ) -> models.Inventory:
        if quantity <= Decimal("0"):
            raise ValueError("Quantity must be greater than zero.")

        inventory = await self.get_or_create(
            warehouse_id=warehouse_id,
            product_id=product_id,
            load=[
                orm.selectinload(models.Inventory.warehouse),
                orm.selectinload(models.Inventory.product)
            ]
        )

        inventory.quantity += quantity

        return await self.repository.update(inventory)

    async def decrease(
            self,
            warehouse_id: UUID,
            product_id: UUID,
            quantity: Decimal,
    ) -> models.Inventory:
        if quantity <= Decimal("0"):
            raise ValueError("Quantity must be greater than zero.")

        try:
            inventory = await self.require(
                warehouse_id=warehouse_id,
                product_id=product_id,
                load=[
                    orm.selectinload(models.Inventory.warehouse),
                    orm.selectinload(models.Inventory.product)
                ]
            )
        except InventoryNotFound:
            raise InsufficientInventory(
                warehouse_id=warehouse_id,
                product_id=product_id,
                available=Decimal("0"),
                requested=quantity,
            )

        available = inventory.quantity - inventory.reserved

        if available < quantity:
            raise InsufficientInventory(
                warehouse_id=inventory.warehouse.id,
                product_id=inventory.product.id,
                available=available,
                requested=quantity,
            )

        inventory.quantity -= quantity

        return await self.repository.update(inventory)

    # async def list_by_warehouse(self):
    #     ...
    #
    # async def list_by_product(self):
    #     ...
    #
    # async def receive(
    #         self,
    #         warehouse_id: UUID,
    #         product_id: UUID,
    #         quantity: Decimal,
    #         created_by: UUID,
    #         comment: str | None = None,
    # ):
    #     ...
    #
    # async def issue(self):
    #     ...
    #
    # async def reserve(self):
    #     ...
    #
    # async def release_reservation(self):
    #     ...
    #
    # async def adjust(self):
    #     ...
    #
    # async def transfer(self):
    #     ...
    #
    # async def available(
    #         warehouse_id,
    #         product_id,
    # ) -> Decimal:
    #     ...
    #
    # async def has_inventory(self):
    #     ...
    #
