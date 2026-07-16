from typing import Sequence
from typing import TYPE_CHECKING
from uuid import UUID

from advanced_alchemy.filters import LimitOffset
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy import orm
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.exceptions.common import WarehouseInactive
from app.repositories.warehouse import WarehouseRepository
from app.schemas import warehouse

if TYPE_CHECKING:
    pass


class WarehousesService(SQLAlchemyAsyncRepositoryService[models.Warehouse]):

    repository_type = WarehouseRepository

    async def require(
            self,
            warehouse_id: UUID,
    ) -> models.Warehouse:
        return await self.repository.require(
            warehouse_id,
        )

    async def require_active(
            self,
            warehouse_id: UUID,
    ) -> models.Warehouse:
        warehouse = await self.require(
            warehouse_id,
        )

        if not warehouse.is_active:
            raise WarehouseInactive(warehouse.id)

        return warehouse

    async def require_by_code(
            self,
            code: str,
    ) -> models.Warehouse:
        return await self.repository.require_by_code(
            code,
        )

    async def create_warehouse(
        self,
        data: warehouse.WarehouseCreate,
    ) -> models.Warehouse:
        return await self.create(
            data.model_dump(),
        )

    async def update_warehouse(
        self,
        warehouse_id: UUID,
        data: warehouse.WarehouseUpdate,
    ) -> models.Warehouse:
        return await self.update(
            data.model_dump(exclude_unset=True),
            item_id=warehouse_id,
        )