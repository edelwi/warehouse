from decimal import Decimal
from typing import Sequence
from uuid import UUID

from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.enums.stock_movement_operation import StockMovementOperation
from app.exceptions.common import StockMovementNotFound
from app.repositories.stock_movement import StockMovementRepository
from app.schemas import stock_movement
from app.schemas.stock_movement import StockMovementCreate
from app.services.inventory import InventoriesService
from app.services.product import ProductsService
from app.services.warehouse import WarehousesService


class StockMovementsService(SQLAlchemyAsyncRepositoryService[models.StockMovement]):
    repository_type = StockMovementRepository

    def __init__(
        self,
        *,
        session,
        auto_commit: bool,
        warehouses_service: WarehousesService,
        products_service: ProductsService,
        inventories_service: InventoriesService,
    ):
        super().__init__(
            session=session,
            auto_commit=auto_commit,
        )
        self.warehouses_service = warehouses_service
        self.products_service = products_service
        self.inventories_service = inventories_service

    def _build_movement(
            self,
            *,
            warehouse_id: UUID,
            product_id: UUID,
            operation: StockMovementOperation,
            quantity: Decimal,
            created_by: UUID,
            comment: str | None,
    ) -> models.StockMovement:
        return models.StockMovement(
            warehouse_id=warehouse_id,
            product_id=product_id,
            operation=operation,
            quantity=quantity,
            created_by=created_by,
            comment=comment,
        )

    async def require(
            self,
            id: UUID,
            *,
            load: Sequence[ORMOption] | None = None,
    ) -> models.StockMovement:
        movement = await self.repository.get_one_or_none(
            id=id,
            load=load,
        )
        if movement is None:
            raise StockMovementNotFound(id=id)
        return movement

    async def receipt(
            self,
            *,
            record: StockMovementCreate,
            created_by: UUID,
    ) -> models.StockMovement:
        return await self.create_movement(
            operation=StockMovementOperation.RECEIPT,
            record=record,
            created_by=created_by,
        )

    async def issue(
            self,
            *,
            record: StockMovementCreate,
            created_by: UUID,
    ) -> models.StockMovement:
        return await self.create_movement(
            operation=StockMovementOperation.ISSUE,
            record=record,
            created_by=created_by,
        )


    async def list_for_product(
        self,
        product_id: UUID,
        warehouse_id: UUID | None = None,
        *,
        load: Sequence[ORMOption] | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[models.StockMovement]:
        return await self.repository.list_for_product(
            warehouse_id=warehouse_id,
            product_id=product_id,
            load=load,
            limit=limit,
            offset=offset,
        )

    async def list_for_warehouse(
        self,
        warehouse_id: UUID,
        *,
        load: Sequence[ORMOption] | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[models.StockMovement]:
        return await self.repository.list_for_warehouse(
            warehouse_id=warehouse_id, load=load, limit=limit, offset=offset
        )

    async def create_movement(
            self,
            *,
            operation: StockMovementOperation,
            record: StockMovementCreate,
            created_by: UUID,
    ) -> models.StockMovement:
        await self.warehouses_service.require(record.warehouse_id)

        await self.products_service.require(record.product_id)

        if operation == StockMovementOperation.RECEIPT:
            await self.inventories_service.increase(
                warehouse_id=record.warehouse_id,
                product_id=record.product_id,
                quantity=record.quantity,
            )

        elif operation == StockMovementOperation.ISSUE:
            await self.inventories_service.decrease(
                warehouse_id=record.warehouse_id,
                product_id=record.product_id,
                quantity=record.quantity,
            )

        else:
            raise NotImplementedError(
                f"Operation {operation!r} is not implemented."
            )

        movement = self._build_movement(
            warehouse_id=record.warehouse_id,
            product_id=record.product_id,
            operation=operation,
            quantity=record.quantity,
            created_by=created_by,
            comment=record.comment,
        )

        return await self.create(movement)