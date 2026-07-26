import asyncio
import logging

from app.enums.topics import Topics
from app.events.new_product import NewProductRecorded
from app.events.stock import StockMovementRecorded
from app.models import Outbox
from app.messaging.event_bus import EventBus
from app.services.outbox import OutboxService

EVENT_TYPES = {
    "stock_movement_record": StockMovementRecorded,
    "new_product_record": NewProductRecorded,
}


class OutboxPublisher:

    POLL_INTERVAL = 1.0

    def __init__(
        self,
        *,
        outbox_service: OutboxService,
        event_bus: EventBus,
    ) -> None:
        self._outbox = outbox_service
        self._event_bus = event_bus
        self._logger = logging.getLogger(__name__)

    async def run(self):
        while True:
            try:
                count = await self._publish_batch()
                if count == 0:
                    await asyncio.sleep(self.POLL_INTERVAL)
            except asyncio.CancelledError:
                raise
            except Exception:
                self._logger.exception("Publisher iteration failed")

    async def _publish_batch(self) -> int:
        unpublished = await self._outbox.get_unpublished()
        # print(f"_publish_batch: unpublished {len(unpublished)}", flush=True)
        # self._logger.info("Found %d unpublished events.", len(unpublished))
        for record in unpublished:
            try:
                await self._publish(record)
                self._logger.debug(
                    "Published %s (%s)",
                    record.id,
                    record.event_type,
                )
            except Exception:
                self._logger.exception(
                    "Failed to publish %s",
                    record.id,
                )
        await self._outbox.session.commit()
        return len(unpublished)

    async def _publish(
            self,
            record: Outbox,
    ) -> None:

        event_cls = EVENT_TYPES.get(record.event_type)
        if event_cls is None:
            self._logger.error(
                "Unknown event type '%s'",
                record.event_type,
            )
            return
        event = event_cls.model_validate(
            record.event_data,
        )

        await self._event_bus.publish(
            topic=Topics(record.topic),
            partition_key=record.partition_key,
            event=event,
        )

        await self._outbox.mark_published(
            outbox_id=record.id,
        )
        ## commit after all
        # await self._outbox.session.commit()