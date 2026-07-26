from typing import TYPE_CHECKING, Sequence, Any
from uuid import UUID

from advanced_alchemy.exceptions import ErrorMessages
from advanced_alchemy.filters import FilterTypes, LimitOffset
from advanced_alchemy.repository import OrderingPair
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from advanced_alchemy.utils.dataclass import Empty
from sqlalchemy import orm
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.enums.log_action import LogAction
from app.enums.log_entity import LogEntity
from app.enums.topics import Topics
from app.events.new_product import NewProductRecorded
from app.models import Product
from app.repositories.product import ProductRepository
from app.schemas import product, log
from app.services import LogsService
from app.services.outbox import OutboxService

if TYPE_CHECKING:
    pass

_DEFAULT_LOAD = [
    orm.selectinload(models.Product.files),
]

class ProductsService(SQLAlchemyAsyncRepositoryService[models.Product]):

    repository_type = ProductRepository

    def __init__(
        self,
        *,
        session,
        auto_commit: bool,
        logs_service: LogsService,
        outbox_service: OutboxService,
    ):
        super().__init__(
            session=session,
            auto_commit=auto_commit,
        )
        self.session = session
        self.logs_service = logs_service
        self.outbox_service = outbox_service

    async def require(
            self,
            product_id: UUID,
            *,
            load: Sequence[ORMOption] = _DEFAULT_LOAD,
    ) -> models.Product:
        return await self.repository.require(
            id=product_id,
            load=load,
        )

    async def list_products(
            self,
            *filters: FilterTypes,
            load: Sequence[ORMOption] = _DEFAULT_LOAD,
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

    async def list_products_with_files(
            self,
            *filters: FilterTypes,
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
            load=_DEFAULT_LOAD,
            execution_options=execution_options,
            order_by=order_by,
            error_messages=error_messages,
        )

    async def require_by_sku(
        self,
        sku: str,
        load: Sequence[ORMOption] = _DEFAULT_LOAD,
    ) -> Product:
        return await self.repository.require_by_sku(sku=sku, load=load)

    async def require_by_barcode(
        self, barcode: str, load: Sequence[ORMOption] = _DEFAULT_LOAD
    ) -> Product:
        return await self.repository.require_by_barcode(barcode=barcode, load=load)

    async def create_product(
        self,
        data: product.ProductCreate,
        created_by: UUID,
    ) -> models.Product:
        try:
            product = await self.create(
                data.model_dump(),
            )
            await self.logs_service.audit(
                log.LogCreate(
                    user_id=created_by,
                    action=LogAction.CREATE,
                    entity=LogEntity.PRODUCT,
                    entity_id=product.id,
                    description="Product created",
                    details={
                        "product_id": str(product.id),
                        "sku": product.sku,
                        "barcode": product.barcode,
                        "name": product.name,
                        "unit": product.unit,
                        "is_active": product.is_active,
                    },
                ),
            )
            await self.outbox_service.store(
                topic=Topics.PRODUCT_EVENTS,
                partition_key=str(product.id),
                event=NewProductRecorded.from_model(product),
            )
            await self.session.commit()
            return await self.require(
                product_id=product.id,
            )
        except Exception as e:
            await self.session.rollback()
            raise

    async def update_product(
        self,
        product_id: UUID,
        data: product.ProductUpdate,
        created_by: UUID,
    ) -> models.Product:
        try:
            product = await self.update(
                data.model_dump(exclude_unset=True),
                item_id=product_id,
            )
            changes = {}
            for field, new_value in data.model_dump(exclude_unset=True).items():
                old_value = getattr(product, field)
                if old_value != new_value:
                    changes[field] = {
                        "old": old_value,
                        "new": new_value,
                    }
            await self.logs_service.audit(
                log.LogCreate(
                    user_id=created_by,
                    action=LogAction.UPDATE,
                    entity=LogEntity.PRODUCT,
                    entity_id=product.id,
                    description="Product updated",
                    details={
                        "changes": changes,
                    },
                ),
            )
            await self.session.commit()
            return await self.require(
                product_id=product.id,
            )
        except Exception:
            await self.session.rollback()
            raise


    async def delete_product(
            self,
            product_id: UUID,
            created_by: UUID,
    ) -> models.Product:
        try:
            product = await self.require(product_id)
            old_values = {
                "is_active": product.is_active,
            }
            product.is_active = False

            updated = await self.repository.update(product)

            changes = {
                "is_active": {
                    "old": old_values["is_active"],
                    "new": product.is_active,
                }
            }
            await self.logs_service.audit(
                log.LogCreate(
                    user_id=created_by,
                    action=LogAction.DELETE,
                    entity=LogEntity.PRODUCT,
                    entity_id=product.id,
                    description="Product deleted",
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