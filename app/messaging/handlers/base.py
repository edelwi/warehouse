from abc import ABC, abstractmethod


class EventHandler(ABC):
    handler_name: str = NotImplemented

    @abstractmethod
    async def handle(self, *, event) -> None:
        ...