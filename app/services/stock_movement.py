from decimal import Decimal
from typing import Sequence
from uuid import UUID

from advanced_alchemy.base import ModelProtocol
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from aiokafka import record
from sqlalchemy import orm
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.enums.log_action import LogAction
from app.enums.log_entity import LogEntity
from app.enums.stock_movement_operation import StockMovementOperation
from app.events.stock import StockMovementRecorded
from app.exceptions.common import StockMovementNotFound
from app.repositories.stock_movement import StockMovementRepository
from app.schemas import stock_movement, log
from app.schemas.stock_movement import StockMovementCreate
from app.services import LogsService
from app.services.event_bus import EventBus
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
        logs_service: LogsService,
        event_bus: EventBus,
    ):
        super().__init__(
            session=session,
            auto_commit=auto_commit,
        )
        self.session = session
        self.warehouses_service = warehouses_service
        self.products_service = products_service
        self.inventories_service = inventories_service
        self.logs_service = logs_service
        self.event_bus = event_bus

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

    async def require_with_details(
            self,
            id: UUID,
    ) -> models.StockMovement:
        _DETAILS_LOAD = [
            orm.selectinload(models.StockMovement.product).selectinload(models.Product.files),
            orm.selectinload(models.StockMovement.warehouse),
            orm.selectinload(
                models.StockMovement.created_by_user,
            )
            # .selectinload(
            #     models.User.roles,
            # ),
        ]
        movement = await self.repository.get_one_or_none(
            id=id,
            load=_DETAILS_LOAD,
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
        try:
            movement = await self._execute_movement(
                operation=StockMovementOperation.RECEIPT,
                record=record,
                created_by=created_by,
            )
            await self.logs_service.audit(
                log.LogCreate(
                    user_id=created_by,
                    action=LogAction.RECEIPT,
                    entity=LogEntity.INVENTORY,
                    entity_id=movement.id,
                    description=(
                        f"Inventory receipt: "
                        f"{record.quantity} units "
                        f"of product {record.product_id} "
                        f"to warehouse {record.warehouse_id}"
                    ),
                    details={
                        "warehouse_id": str(record.warehouse_id),
                        "product_id": str(record.product_id),
                        "quantity": str(record.quantity),
                        "movement_id": str(movement.id),
                        "operation": StockMovementOperation.RECEIPT.value,
                    },
                ),
            )
            await self.session.commit()
        except Exception:
            await self.session.rollback()
            raise

        # TODO: Replace with Transactional Outbox.
        await self.event_bus.publish(
            partition_key=str(movement.product_id),
            event=StockMovementRecorded(
                movement_id=movement.id,
                product_id=movement.product_id,
                warehouse_id=movement.warehouse_id,
                movement_type=movement.operation,
                quantity=movement.quantity,
                created_at=movement.created_at,
            ),
        )
        return movement

    async def issue(
            self,
            *,
            record: StockMovementCreate,
            created_by: UUID,
    ) -> models.StockMovement:
        try:
            movement = await self._execute_movement(
                operation=StockMovementOperation.ISSUE,
                record=record,
                created_by=created_by,
            )
            await self.logs_service.audit(
                log.LogCreate(
                    user_id=created_by,
                    action=LogAction.ISSUE,
                    entity=LogEntity.INVENTORY,
                    entity_id=movement.id,
                    description=(
                        f"Inventory issue: "
                        f"{record.quantity} units "
                        f"of product {record.product_id} "
                        f"to warehouse {record.warehouse_id}"
                    ),
                    details={
                        "warehouse_id": str(record.warehouse_id),
                        "product_id": str(record.product_id),
                        "quantity": str(record.quantity),
                        "movement_id": str(movement.id),
                        "operation": StockMovementOperation.ISSUE.value
                    },
                ),
            )
            await self.session.commit()

        except Exception:
            await self.session.rollback()
            raise

        # TODO: Replace with Transactional Outbox.
        await self.event_bus.publish(
            partition_key=str(movement.product_id),
            event=StockMovementRecorded(
                movement_id=movement.id,
                product_id=movement.product_id,
                warehouse_id=movement.warehouse_id,
                movement_type=movement.operation,
                quantity=movement.quantity,
                created_at=movement.created_at,
            ),
        )
        return movement

    async def list_for_product(
        self,
        product_id: UUID,
        warehouse_id: UUID | None = None,
        *,
        load: Sequence[ORMOption] | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> tuple[list[models.StockMovement], int]:
        return await self.repository.list_for_product(
            warehouse_id=warehouse_id,
            product_id=product_id,
            load=load,
            limit=limit,
            offset=offset,
        )

    async def list_for_product_with_details(
        self,
        product_id: UUID,
        warehouse_id: UUID | None = None,
        *,
        limit: int | None = None,
        offset: int | None = None,
    ) -> tuple[list[models.StockMovement], int]:
        _DETAILS_LOAD = [
            orm.selectinload(
                models.StockMovement.product,
            ).selectinload(models.Product.files),
            orm.selectinload(
                models.StockMovement.warehouse,
            ),
            orm.selectinload(
                models.StockMovement.created_by_user,
            )
        ]
        return await self.repository.list_for_product(
            warehouse_id=warehouse_id,
            product_id=product_id,
            load=_DETAILS_LOAD,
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
    ) -> tuple[list[models.StockMovement], int]:
        return await self.repository.list_for_warehouse(
            warehouse_id=warehouse_id, load=load, limit=limit, offset=offset
        )

    async def list_for_warehouse_with_details(
        self,
        warehouse_id: UUID,
        *,
        load: Sequence[ORMOption] | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> tuple[list[models.StockMovement], int]:
        _DETAILS_LOAD = [
            orm.selectinload(
                models.StockMovement.product,
            ).selectinload(models.Product.files),
            orm.selectinload(
                models.StockMovement.warehouse,
            ),
            orm.selectinload(
                models.StockMovement.created_by_user,
            )
        ]
        return await self.repository.list_for_warehouse(
            warehouse_id=warehouse_id, load=_DETAILS_LOAD, limit=limit, offset=offset
        )

    async def list_movements(
            self,
        *,
        warehouse_id: UUID | None = None,
        product_id: UUID | None = None,
        limit: int,
        offset: int,
    )-> tuple[list[models.StockMovement], int]:
        return await self.repository.list_with_relations(
            warehouse_id=warehouse_id, product_id=product_id, limit=limit, offset=offset
        )

    async def _execute_movement(
            self,
            *,
            operation: StockMovementOperation,
            record: StockMovementCreate,
            created_by: UUID,
    ) -> ModelProtocol:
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
