import json

import modern_di
from aiokafka import ConsumerRecord
from modern_di import Scope

from app.messaging.event_router import EVENTS


class EventDispatcher:

    def __init__(
        self,
        *,
        app_container: modern_di.Container,
    ) -> None:
        self._app_container = app_container

    async def dispatch(
        self,
        message: ConsumerRecord,
    ) -> None:
        payload = json.loads(message.value)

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

            await handler.handle(event=event)