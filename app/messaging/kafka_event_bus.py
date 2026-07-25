from aiokafka import AIOKafkaProducer
from pydantic import BaseModel

from app.enums.topics import Topics
from app.events.base import Event
from app.services.event_bus import EventBus


class KafkaEventBus(EventBus):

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
        topic: Topics = Topics.STOCK_EVENTS,
    ) -> None:
        await self._producer.send_and_wait(
            topic=topic,
            key=partition_key.encode("utf-8"),
            value=event.model_dump_json().encode("utf-8"),
        )