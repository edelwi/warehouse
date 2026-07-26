import asyncio
import json
import logging

import modern_di
from aiokafka import AIOKafkaConsumer
from aiokafka.structs import ConsumerRecord
from modern_di import Scope

from app.enums.topics import Topics
from app.messaging.dlq_publisher import DeadLetterPublisher
from app.messaging.event_router import EVENTS
from app.messaging.retry import RetryPolicy

class BaseKafkaConsumer:

    def __init__(
            self,
            *,
            consumer: AIOKafkaConsumer,
            app_container: modern_di.Container,
            dlq_publisher: DeadLetterPublisher,
    ) -> None:
        self._consumer = consumer
        self._app_container = app_container
        self._logger = logging.getLogger(__name__)
        self._dlq_publisher = dlq_publisher

    async def run(self):
        async for message in self._consumer:
            try:
                await self._process_with_retry(message)
                await self._consumer.commit()

            except asyncio.CancelledError:
                raise

            except Exception:
                self._logger.exception(
                    "Message processing failed",
                )

    async def _process_with_retry(
            self,
            message: ConsumerRecord,
    ) -> None:
        for index, delay in enumerate(RetryPolicy.iter_delays()):
            try:
                await self._handle_message(message)
                return

            except asyncio.CancelledError:
                raise

            except Exception as exc:
                is_last_attempt = index == len(RetryPolicy.delays) - 1
                if is_last_attempt:
                    self._logger.error(
                        "Message processing failed after %d attempts. Sending to DLQ.",
                        len(RetryPolicy.delays),
                        exc_info=exc,
                    )
                    await self._publish_to_dlq(
                        message,
                        exc,
                    )
                    return

                self._logger.warning(
                    "Processing failed. Retrying in %s seconds.",
                    delay.total_seconds(),
                    exc_info=exc,
                )

                await asyncio.sleep(
                    delay.total_seconds(),
                )

    async def _handle_message(
            self,
            message: ConsumerRecord,
    ) -> None:
        payload = json.loads(message.value.decode("utf-8"))

        registration = EVENTS.get(payload["event_type"])

        if registration is None:
            raise ValueError(f"Unknown event type: {payload['event_type']}")

        event = registration.event_type.model_validate(payload)

        async with self._app_container.build_child_container(
                scope=Scope.REQUEST,
        ) as request_container:
            handler = request_container.resolve(
                registration.handler_type,
            )

            await handler.handle(event=event)

    async def _publish_to_dlq(
            self,
            message: ConsumerRecord,
            exc: Exception,
    ) -> None:

        await self._dlq_publisher.publish(
            message=message,
            error=exc,
        )