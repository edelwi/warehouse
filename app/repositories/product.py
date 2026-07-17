from typing import Sequence
from uuid import UUID

from advanced_alchemy.repository import SQLAlchemyAsyncRepository
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.exceptions.common import ProductNotFound


class ProductRepository(SQLAlchemyAsyncRepository[models.Product]):
    model_type = models.Product

    async def require(
        self,
        id: UUID,
        *,
        load: Sequence[ORMOption] | None = None,
    ) -> models.Product:
        product = await self.get_one_or_none(
            models.Product.id == id,
            load=load,
        )
        if product is None:
            raise ProductNotFound(
                id=id,
            )
        return product


    async def require_by_sku(
        self,
        sku: str,
        *,
        load: Sequence[ORMOption] | None = None,
    ) -> models.Product:
        product = await self.get_one_or_none(
            models.Product.sku == sku,
            load=load,
        )
        if product is None:
            raise ProductNotFound(
                sku=sku,
            )
        return product

    async def require_by_barcode(
        self,
        barcode: str,
        *,
        load: Sequence[ORMOption] | None = None,
    ) -> models.Product:
        product = await self.get_one_or_none(
            models.Product.barcode == barcode,
            load=load,
        )
        if product is None:
            raise ProductNotFound(
                barcode=barcode,
            )
        return product
