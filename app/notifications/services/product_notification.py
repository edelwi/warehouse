import logging

from app.events.new_product import NewProductRecorded
from app.exceptions.common import ProductNotFound
from app.services.product import ProductsService

logger = logging.getLogger(__name__)


class ProductNotificationService:
    def __init__(
            self,
            products_service: ProductsService,
    ):
        self.products_service = products_service
        logger.info("ProductNotificationService created")

    async def notify(
            self,
            *,
            event: NewProductRecorded,
    ) -> None:

        try:
            product = await self.products_service.require(product_id=event.product_id)
        except ProductNotFound:
            print(f"Product not found {event.product_id}")
            return

        print(
            f"{event.event_type}: "
            f"{product.name} "
            f"{product.sku} ",
            flush=True
        )
