from decimal import Decimal
from typing import Sequence
from uuid import UUID

from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.enums.stock_movement_type import StockMovementOperation
from app.repositories.stock_movement import StockMovementRepository


class StockMovementsService(SQLAlchemyAsyncRepositoryService[models.StockMovement]):
    repository_type = StockMovementRepository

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

    async def record(
            self,
            movement: stock_movement.StockMovementCreate,
    ) -> models.StockMovement:
        return await self.create(
            movement.model_dump(),
        )
