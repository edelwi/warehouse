from typing import TYPE_CHECKING, Sequence, Any
from uuid import UUID

from advanced_alchemy.exceptions import ErrorMessages
from advanced_alchemy.filters import FilterTypes, LimitOffset
from advanced_alchemy.repository import OrderingPair
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from advanced_alchemy.utils.dataclass import Empty
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.models import Product
from app.repositories.product import ProductRepository
from app.schemas import product

if TYPE_CHECKING:
    pass


class ProductsService(SQLAlchemyAsyncRepositoryService[models.Product]):

    repository_type = ProductRepository

    async def require(
            self,
            product_id: UUID,
            *,
            load: Sequence[ORMOption] | None = None,
    ) -> models.Product:
        return await self.repository.require(
            id=product_id,
            load=load,
        )

    async def list_products(
            self,
            *filters: FilterTypes,
            load: Sequence[ORMOption] | None = None,
            execution_options: dict[str, Any] | None = None,
            order_by: Sequence[OrderingPair] | OrderingPair | None = None,
            error_messages: ErrorMessages | None = Empty,
            limit: int = 20,
            offset: int = 0,
    ) -> tuple[Sequence[models.Product], int]:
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

    async def require_by_sku(
        self,
        sku: str,
        load: Sequence[ORMOption] | None = None,
    ) -> Product:
        return await self.repository.require_by_sku(sku=sku, load=load)

    async def require_by_barcode(
        self, barcode: str, load: Sequence[ORMOption] | None = None
    ) -> Product:
        return await self.repository.require_by_barcode(barcode=barcode, load=load)

    async def create_product(
        self,
        data: product.ProductCreate,
    ) -> models.Product:
        return await self.create(
            data.model_dump(),
        )

    async def update_product(
        self,
        product_id: UUID,
        data: product.ProductUpdate,
    ) -> models.Product:
        return await self.update(
            data.model_dump(exclude_unset=True),
            item_id=product_id,
        )

    async def delete_product(
            self,
            product_id: UUID,
    ) -> models.Product:
        product = await self.require(product_id)

        product.is_active = False

        return await self.repository.update(product)