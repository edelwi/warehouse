import asyncio
import logging

import modern_di
from aiokafka import AIOKafkaConsumer
from aiokafka.structs import ConsumerRecord
from modern_di import Scope

from app.events.stock import StockMovementRecorded
from app.notifications.service import NotificationService

logger = logging.getLogger(__name__)


class StockEventsConsumer:
    event_type = StockMovementRecorded

    def __init__(
        self,
        *,
        consumer: AIOKafkaConsumer,
        app_container: modern_di.Container,
    ) -> None:
        self._consumer = consumer
        self._app_container = app_container

    async def run(self) -> None:
        async for message in self._consumer:
            try:
                await self._handle_message(message)
                await self._consumer.commit()
            except asyncio.CancelledError:
                raise
            except Exception:
                self._logger.exception(
                    "Failed to process message",
                )

    async def _handle_message(
        self,
        message: ConsumerRecord,
    ) -> None:
        event = self.event_type.model_validate_json(message.value)
        async with self._app_container.build_child_container(
                scope=Scope.REQUEST,
        ) as request_container:

            notification_service = request_container.resolve(
                NotificationService,
            )

            await notification_service.notify(event=event)
