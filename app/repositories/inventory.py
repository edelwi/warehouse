from uuid import UUID

from advanced_alchemy.repository import SQLAlchemyAsyncRepository
from sqlalchemy import orm, Sequence
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.exceptions.common import InventoryNotFound


class InventoryRepository(SQLAlchemyAsyncRepository[models.Inventory]):
    model_type = models.Inventory

    async def require_by_product(
        self,
        warehouse_id: UUID,
        product_id: UUID,
        *,
        load: Sequence[ORMOption] | None = None,
    ) -> models.Inventory:

        inventory = await self.get_one_or_none(
            models.Inventory.warehouse_id == warehouse_id,
            models.Inventory.product_id == product_id,
            load=load,
        )
        if inventory is None:
            raise InventoryNotFound(
                warehouse_id=warehouse_id,
                product_id=product_id,
            )

        return inventory

    async def list_by_warehouse(
        self,
        warehouse_id: UUID,
        *,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[models.Inventory]:
        return await self.list(
            models.Inventory.warehouse_id == warehouse_id,
            limit=limit,
            offset=offset,
        )

    async def list_by_product(
        self,
        product_id: UUID,
        *,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[models.Inventory]:
        return await self.list(
            models.Inventory.product_id == product_id, limit=limit, offset=offset
        )

    async def require_with_relations(
        self, warehouse_id: UUID, product_id: UUID
    ) -> models.Inventory | None:
        return await self.require_by_product(
            warehouse_id=warehouse_id,
            product_id=product_id,
            load=[
                orm.selectinload(
                    models.Inventory.product,
                ),
                orm.selectinload(
                    models.Inventory.warehouse,
                ),
            ],
        )
