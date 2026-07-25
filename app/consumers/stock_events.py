import asyncio
import json
import logging

import modern_di
from aiokafka import AIOKafkaConsumer
from aiokafka.structs import ConsumerRecord
from modern_di import Scope

from app.messaging.event_router import EVENTS


class StockEventsConsumer:
    # event_type = StockMovementRecorded

    def __init__(
        self,
        *,
        consumer: AIOKafkaConsumer,
        app_container: modern_di.Container,
    ) -> None:
        self._consumer = consumer
        self._app_container = app_container
        self._logger =  logging.getLogger(__name__)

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
        payload = json.loads(message.value.decode("utf-8"))

        registration = EVENTS.get(payload["event_type"])

        if registration is None:
            raise ValueError(
                f"Unknown event type: {payload['event_type']}"
            )

        event = registration.event_type.model_validate(payload)

        async with self._app_container.build_child_container(
                scope=Scope.REQUEST,
        ) as request_container:
            handler = request_container.resolve(
                registration.handler_type,
            )

            await handler.handle(event)
