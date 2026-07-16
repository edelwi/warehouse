from typing import Sequence

from advanced_alchemy.repository import SQLAlchemyAsyncRepository
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.exceptions.common import WarehouseNotFound


class WarehouseRepository(SQLAlchemyAsyncRepository[models.Warehouse]):
    model_type = models.Warehouse

    async def require_by_code(
        self,
        code: str,
        *,
        load: Sequence[ORMOption] | None = None,
    ) -> models.Warehouse:
        wh = await self.get_one_or_none(
            models.Warehouse.code == code,
            load=load,
        )
        if wh is None:
            raise WarehouseNotFound(
                code=code,
            )
        return wh