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
from app.enums.log_action import LogAction
from app.enums.log_entity import LogEntity
from app.exceptions.common import WarehouseInactive
from app.repositories.warehouse import WarehouseRepository
from app.schemas import warehouse, log
from app.services import LogsService

if TYPE_CHECKING:
    pass


class WarehousesService(SQLAlchemyAsyncRepositoryService[models.Warehouse]):

    repository_type = WarehouseRepository

    def __init__(
        self,
        *,
        session,
        auto_commit: bool,
        logs_service: LogsService,
    ):
        super().__init__(
            session=session,
            auto_commit=auto_commit,
        )
        self.session = session
        self.logs_service = logs_service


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
        created_by: UUID,
    ) -> models.Warehouse:
        try:
            wh = await self.create(
                data.model_dump(),
            )
            await self.logs_service.audit(
                log.LogCreate(
                    user_id=created_by,
                    action=LogAction.CREATE,
                    entity=LogEntity.WAREHOUSE,
                    entity_id=wh.id,
                    description="Warehouse created",
                    details={
                        "code": wh.code,
                        "name": wh.name,
                        "description": wh.description,
                        "is_active": wh.is_active,
                    },
                ),
            )
            await self.session.commit()
            return wh
        except Exception:
            await self.session.rollback()
            raise

    async def update_warehouse(
        self,
        warehouse_id: UUID,
        data: warehouse.WarehouseUpdate,
        created_by: UUID,
    ) -> models.Warehouse:
        try:
            wh = await self.update(
                data.model_dump(exclude_unset=True),
                item_id=warehouse_id,
            )
            changes = {}
            for field, new_value in data.model_dump(exclude_unset=True).items():
                old_value = getattr(wh, field)
                if old_value != new_value:
                    changes[field] = {
                        "old": old_value,
                        "new": new_value,
                    }
            await self.logs_service.audit(
                log.LogCreate(
                    user_id=created_by,
                    action=LogAction.UPDATE,
                    entity=LogEntity.WAREHOUSE,
                    entity_id=wh.id,
                    description="Warehouse updated",
                    details={
                        "changes": changes,
                    },
                ),
            )
            await self.session.commit()
            return wh
        except Exception:
            await self.session.rollback()
            raise

    async def delete_warehouse(
        self,
        warehouse_id: UUID,
            created_by: UUID,
    ) -> models.Warehouse:
        try:
            wh = await self.require(warehouse_id)
            old_values = {
                "is_active": wh.is_active,
            }
            wh.is_active = False

            updated = await self.repository.update(wh)

            changes = {
                "is_active": {
                    "old": old_values["is_active"],
                    "new": wh.is_active,
                }
            }
            await self.logs_service.audit(
                log.LogCreate(
                    user_id=created_by,
                    action=LogAction.DELETE,
                    entity=LogEntity.WAREHOUSE,
                    entity_id=wh.id,
                    description="Warehouse deleted",
                    details={
                        "changes": changes,
                    },
                ),
            )
            await self.session.commit()
            return updated
        except Exception:
            await self.session.rollback()
            raise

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