from aiokafka import AIOKafkaProducer
from pydantic import BaseModel

from app.events.base import Event
from app.services.event_bus import EventBus


class KafkaEventBus(EventBus):
    TOPIC = "stock-events"

    def __init__(
            self,
            producer: AIOKafkaProducer,
    ) -> None:
        self._producer = producer

    async def publish(
        self,
        *,
        partition_key: str,
        event: Event,
    ) -> None:
        await self._producer.send_and_wait(
            topic=self.TOPIC,
            key=partition_key.encode("utf-8"),
            value=event.model_dump_json().encode("utf-8"),
        )