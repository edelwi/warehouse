import asyncio

from modern_di import Scope

from app import ioc
from app.messaging.kafka_event_bus import KafkaEventBus
from app.notifications import build_container
from app.publishers.outbox import OutboxPublisher
from app.resources.kafka import create_kafka_producer
from app.services.outbox import OutboxService


async def main():
    producer_factory = create_kafka_producer()
    producer = await anext(producer_factory)

    try:
        event_bus = KafkaEventBus(
            producer=producer,
        )
        app_container = build_container()

        async with app_container.build_child_container(
                scope=Scope.REQUEST,
        ) as request_container:

            outbox_service = request_container.resolve(
                OutboxService,
            )
            publisher = OutboxPublisher(
                outbox_service=outbox_service,
                event_bus=event_bus,
            )
            print("Publishing run", flush=True)
            await publisher.run()

    finally:
        await producer_factory.aclose()


if __name__ == "__main__":
    asyncio.run(main())