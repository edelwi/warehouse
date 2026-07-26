import logging

from app.events.stock import StockMovementRecorded
from app.exceptions.common import ProductNotFound, WarehouseNotFound
from app.services.product import ProductsService
from app.services.warehouse import WarehousesService

logger = logging.getLogger(__name__)


class StockNotificationService:
    def __init__(
            self,
            products_service: ProductsService,
            warehouses_service: WarehousesService,
    ):
        self.products_service = products_service
        self.warehouses_service = warehouses_service
        logger.info("StockNotificationService created")

    async def notify(
        self,
        *,
        event: StockMovementRecorded,
    ) -> None:
        
        try:
            product = await self.products_service.require(product_id=event.product_id)
        except ProductNotFound:
            print(f"Product not found {event.product_id}")
            return
        try:
            warehouse = await self.warehouses_service.require(warehouse_id=event.warehouse_id)
        except WarehouseNotFound:
            print(f"Warehouse not found {event.warehouse_id}")
            return

        print(
            f"{event.movement_type}: "
            f"{product.name} "
            f"{event.quantity} "
            f"@ {warehouse.name}",
            flush=True
        )
