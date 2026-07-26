from app.events.stock import StockMovementRecorded
from app.notifications.service import NotificationService


class StockMovementRecordedHandler:

    def __init__(
        self,
        notification_service: NotificationService,
    ):
        self._notification_service = notification_service

    async def handle(
        self,
            *,
        event: StockMovementRecorded,
    ):
        # raise RuntimeError("Boom!")
        await self._notification_service.notify(event=event)