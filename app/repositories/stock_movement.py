from typing import Sequence
from uuid import UUID

from advanced_alchemy.repository import SQLAlchemyAsyncRepository
from sqlalchemy import orm
from sqlalchemy.orm.interfaces import ORMOption

from app import models


class StockMovementRepository(SQLAlchemyAsyncRepository[models.StockMovement]):
    model_type = models.StockMovement

    # async def list_for_product(
    #     self,
    #     product_id: UUID,
    #     *,
    #     limit: int | None = None,
    #     offset: int | None = None,
    # ) -> list[models.StockMovement]:
    #     return await self.list(
    #         models.StockMovement.product_id == product_id,
    #         order_by=models.StockMovement.created_at.desc(),
    #         limit=limit,
    #         offset=offset,
    #     )

    async def list_for_warehouse(
        self,
        warehouse_id: UUID,
        *,
        load: Sequence[ORMOption] | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[models.StockMovement]:
        return await self.list(
            models.StockMovement.warehouse_id == warehouse_id,
            load=load,
            order_by=(models.StockMovement.created_at.desc()),
            limit=limit,
            offset=offset,
        )

    async def list_for_product(
            self,
            product_id: UUID,
            *,
            warehouse_id: UUID | None = None,
            load: Sequence[ORMOption] | None = None,
            limit: int | None = None,
            offset: int | None = None,
    ) -> list[models.StockMovement]:
        filters = [
            models.StockMovement.product_id == product_id,
        ]

        if warehouse_id is not None:
            filters.append(
                models.StockMovement.warehouse_id == warehouse_id,
            )

        return await self.list(
            *filters,
            load=load,
            limit=limit,
            offset=offset,
            order_by=[models.StockMovement.created_at.desc()],
        )

    async def list_with_relations(
        self,
        product_id: UUID,
        warehouse_id: UUID,
        *,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[models.StockMovement]:
        return await self.list(
            models.StockMovement.product_id == product_id,
            models.StockMovement.warehouse_id == warehouse_id,
            load=[
                orm.selectinload(
                    models.StockMovement.product,
                ),
                orm.selectinload(
                    models.StockMovement.warehouse,
                ),
                orm.selectinload(models.StockMovement.created_by_user),
            ],
            limit=limit,
            offset=offset,
        )
