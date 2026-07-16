from decimal import Decimal
from typing import TYPE_CHECKING, Sequence
from uuid import UUID

from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.repositories.inventory import InventoryRepository
from app.services.product import ProductsService
from app.services.stock_movement import StockMovementsService
from app.services.warehouse import WarehousesService

if TYPE_CHECKING:
    pass


class InventoryService(SQLAlchemyAsyncRepositoryService[models.Inventory]):

    repository_type = InventoryRepository

    def __init__(
        self,
        *,
        session,
        auto_commit: bool,
        warehouses_service: WarehousesService,
        products_service: ProductsService,
        stock_movements_service: StockMovementsService,
    ):
        super().__init__(
            session=session,
            auto_commit=auto_commit,
        )
        self.warehouses_service = warehouses_service
        self.products_service = products_service
        self.stock_movements_service = stock_movements_service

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

    async def list_by_warehouse(self):
        ...

    async def list_by_product(self):
        ...

    async def receive(
            self,
            warehouse_id: UUID,
            product_id: UUID,
            quantity: Decimal,
            created_by: UUID,
            comment: str | None = None,
    ):
        ...

    async def issue(self):
        ...

    async def reserve(self):
        ...

    async def release_reservation(self):
        ...

    async def adjust(self):
        ...

    async def transfer(self):
        ...

    async def available(
            warehouse_id,
            product_id,
    ) -> Decimal:
        ...

    async def has_inventory(self):
        ...