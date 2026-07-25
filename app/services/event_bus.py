# app/services/event_bus.py

from abc import abstractmethod
from typing import Protocol

from app.enums.topics import Topics
from app.events.base import Event


class EventBus(Protocol):

    @abstractmethod
    async def publish(
        self,
        *,
        partition_key: str,
        event: Event,
        topic: Topics
    ) -> None: ...
