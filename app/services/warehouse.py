from typing import Sequence, Any
from typing import TYPE_CHECKING
from uuid import UUID

from advanced_alchemy.exceptions import ErrorMessages
from advanced_alchemy.filters import LimitOffset, FilterTypes
from advanced_alchemy.repository import OrderingPair
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from advanced_alchemy.utils.dataclass import Empty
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
        *,
        load: Sequence[ORMOption] | None = None,
    ) -> models.Warehouse:
        return await self.repository.require(
            id=warehouse_id,
            load=load,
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

    async def delete_warehouse(
        self,
        warehouse_id: UUID,
    ) -> models.Warehouse:
        wh = await self.require(warehouse_id)

        wh.is_active = False

        return await self.repository.update(wh)

    # async def list_warehouses(
    #     self,
    #     *,
    #     limit: int = 20,
    #     offset: int = 0,
    #     order_by: Sequence[OrderingPair] | None = None,
    # ) -> tuple[Sequence[models.Warehouse], int]:
    #     return await self.get_many_and_count(
    #         LimitOffset(limit=limit, offset=offset),
    #         order_by=order_by,
    #     )

    async def list_warehouses(
            self,
            *filters: FilterTypes,
            load: Sequence[ORMOption] | None = None,
            execution_options: dict[str, Any] | None = None,
            order_by: Sequence[OrderingPair] | OrderingPair | None = None,
            error_messages: ErrorMessages | None = Empty,
            limit: int = 20,
            offset: int = 0,
    ) -> tuple[Sequence[models.Warehouse], int]:
        return await self.list_and_count(
            *filters,
            LimitOffset(
                limit=limit,
                offset=offset,
            ),
            load=load,
            execution_options=execution_options,
            order_by=order_by,
            error_messages=error_messages,
        )