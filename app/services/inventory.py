from decimal import Decimal
from typing import TYPE_CHECKING, Sequence
from uuid import UUID

from advanced_alchemy.filters import LimitOffset
from advanced_alchemy.repository import OrderingPair
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy import orm
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.exceptions.common import InventoryNotFound

from app.exceptions.stock import InsufficientInventory
from app.repositories.inventory import InventoryRepository
from app.schemas.inventory import InventorySummary
from app.services import DECIMAL_ZERO
import sqlalchemy as sa


if TYPE_CHECKING:
    pass



class InventoriesService(SQLAlchemyAsyncRepositoryService[models.Inventory]):

    repository_type = InventoryRepository

    _DEFAULT_LOAD = [
        orm.selectinload(models.Inventory.warehouse),
        orm.selectinload(models.Inventory.product).selectinload(models.Product.files),
    ]

    def __init__(
        self,
        *,
        session,
        auto_commit: bool,
        # warehouses_service: WarehousesService,
        # products_service: ProductsService,
        # stock_movements_service: StockMovementsService,
    ):
        super().__init__(
            session=session,
            auto_commit=auto_commit,
        )
        self.session = session
        # self.warehouses_service = warehouses_service
        # self.products_service = products_service
        # self.stock_movements_service = stock_movements_service

    async def require_with_details(
            self,
            inventory_id: UUID,
            *,
            load: Sequence[ORMOption] | None = None,
    ) -> models.Inventory:
        return await self.repository.require_by_id(
            inventory_id,
            load=self._DEFAULT_LOAD,
        )

    async def require_by_product_with_details(
            self,
            product_id: UUID,
            warehouse_id: UUID | None = None,
    ) -> models.Inventory:
        return await self.repository.require_by_product(
            warehouse_id=warehouse_id,
            product_id=product_id,
            load=self._DEFAULT_LOAD,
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
            return await self.create(
                models.Inventory(
                    warehouse_id=warehouse_id,
                    product_id=product_id,
                    quantity=DECIMAL_ZERO,
                    reserved=DECIMAL_ZERO,
                )
            )

        return inventory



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
            load=self._DEFAULT_LOAD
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
            inventory = await self.require_by_product_with_details(
                warehouse_id=warehouse_id,
                product_id=product_id,
            )
        except InventoryNotFound:
            raise InsufficientInventory(
                warehouse_id=warehouse_id,
                product_id=product_id,
                available=Decimal("0"),
                requested=quantity,
            )

        available = inventory.available

        if inventory.available < quantity:
            raise InsufficientInventory(
                warehouse_id=inventory.warehouse.id,
                product_id=inventory.product.id,
                available=available,
                requested=quantity,
            )

        inventory.quantity -= quantity

        return await self.repository.update(inventory)

    async def list_inventory(
            self,
            *,
            warehouse_id: UUID | None = None,
            product_id: UUID | None = None,
            order_by: Sequence[OrderingPair] | OrderingPair | None = None,
            limit: int = 20,
            offset: int = 0,
    ) -> tuple[Sequence[models.Inventory], int]:
        filters = []

        if warehouse_id is not None:
            filters.append(models.Inventory.warehouse_id == warehouse_id)

        if product_id is not None:
            filters.append(models.Inventory.product_id == product_id)

        return await self.list_and_count(
            *filters,
            LimitOffset(
                limit=limit,
                offset=offset,
            ),
            load=[
                orm.selectinload(models.Inventory.product),
                orm.selectinload(models.Inventory.warehouse),
            ],
            order_by=order_by,
        )

    async def list_by_warehouse(
            self,
            warehouse_id: UUID,
            *,
            order_by: Sequence[OrderingPair] | OrderingPair | None = None,
            limit: int = 20,
            offset: int = 0,
    ) -> tuple[Sequence[models.Inventory], int]:
        return await self.list_and_count(
            models.Inventory.warehouse_id == warehouse_id,
            LimitOffset(
                limit=limit,
                offset=offset,
            ),
            order_by=order_by,
        )

    async def list_by_product(
        self,
        product_id: UUID,
        *,
        order_by: Sequence[OrderingPair] | OrderingPair | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[Sequence[models.Inventory], int]:
        return await self.list_and_count(
            models.Inventory.product_id == product_id,
            LimitOffset(
                limit=limit,
                offset=offset,
            ),
            order_by=order_by,
        )

    async def list_in_stock(
        self,
        *,
        order_by: Sequence[OrderingPair] | OrderingPair | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[Sequence[models.Inventory], int]:
        return await self.list_and_count(
            (models.Inventory.quantity - models.Inventory.reserved) > 0,
            LimitOffset(
                limit=limit,
                offset=offset,
            ),
            order_by=order_by,
        )


    async def list_negative(
            self,
            *,
            order_by: Sequence[OrderingPair] | OrderingPair | None = None,
            limit: int = 20,
            offset: int = 0,
    ) -> tuple[Sequence[models.Inventory], int]:
        return await self.list_and_count(
            models.Inventory.quantity < 0,
            LimitOffset(
                limit=limit,
                offset=offset,
            ),
            order_by=order_by,
        )

    async def warehouse_summary(
        self,
        warehouse_id: UUID,
    ) -> InventorySummary:
        stmt = (
            sa.select(
                sa.func.count(),
                sa.func.coalesce(sa.func.sum(models.Inventory.quantity), 0),
                sa.func.coalesce(sa.func.sum(models.Inventory.reserved), 0),
                sa.func.coalesce(
                    sa.func.sum(
                        models.Inventory.quantity - models.Inventory.reserved,
                    ),
                    0,
                ),
            )
            .where(models.Inventory.warehouse_id == warehouse_id)
        )

        products, quantity, reserved, available = (
            await self.session.execute(stmt)
        ).one()

        return InventorySummary(
            products=products,
            quantity=quantity,
            reserved=reserved,
            available=available,
        )