from app.events.new_product import NewProductRecorded
from app.messaging.handlers.base import EventHandler
from app.notifications.services.product_notification import ProductNotificationService

from app.services.idempotency_service import IdempotencyService


class NewProductRecordedHandler(EventHandler):
    handler_name = "new_product_notification"

    def __init__(
        self,
        *,
        product_notification_service: ProductNotificationService,
        idempotency_service: IdempotencyService,
    ):
        self._product_notification_service = product_notification_service
        self._idempotency = idempotency_service

    async def handle(
        self,
            *,
        event: NewProductRecorded,
    ):
        # raise RuntimeError("Boom!")
        await self._idempotency.execute(
            event_id=event.product_id,
            handler_name=self.handler_name,
            callback=lambda: self._product_notification_service.notify(
                event=event,
            ),
        )