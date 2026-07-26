from app.events.stock import StockMovementRecorded
from app.messaging.handlers.base import EventHandler

from app.notifications.services.stock_notification import StockNotificationService
from app.services.idempotency_service import IdempotencyService


class StockMovementRecordedHandler(EventHandler):
    handler_name = "stock_notification"

    def __init__(
        self,
        *,
        stock_notification_service: StockNotificationService,
        idempotency_service: IdempotencyService,
    ):
        self._stock_notification_service = stock_notification_service
        self._idempotency = idempotency_service

    async def handle(
        self,
            *,
        event: StockMovementRecorded,
    ):
        # raise RuntimeError("Boom!")
        await self._idempotency.execute(
            event_id=event.movement_id,
            handler_name=self.handler_name,
            callback=lambda: self._stock_notification_service.notify(
                event=event,
            ),
        )