import json
from datetime import datetime, timezone

from aiokafka import ConsumerRecord

from app.enums.topics import Topics
from app.events.dead_letter import DeadLetterEvent
from app.messaging.event_bus import EventBus


class DeadLetterPublisher:

    def __init__(
        self,
        *,
        event_bus: EventBus,
    ):
        self._event_bus = event_bus

    async def publish(
            self,
            *,
            message: ConsumerRecord,
            error: Exception,
    ):
        event = DeadLetterEvent(
            original_topic=message.topic,
            partition_key=message.key.decode("utf-8"),
            error_type=type(error).__name__,
            error_message=str(error),
            failed_at=datetime.now(timezone.utc),
            payload=json.loads(message.value),
        )

        await self._event_bus.publish(
            topic=Topics.STOCK_EVENTS_DLQ,
            partition_key=event.partition_key,
            event=event,
        )