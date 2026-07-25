import asyncio

from modern_di import Scope

from app import ioc
from app.notifications import build_container
from app.publishers.outbox import OutboxPublisher
from app.resources.kafka import create_kafka_producer


async def main():
    # app_container = build_container()
    #
    # async with app_container.build_child_container(
    #         scope=Scope.REQUEST,
    # ) as request_container:
    #     publisher = request_container.resolve(OutboxPublisher)
    #
    #     await publisher.run()

    producer_factory = create_kafka_producer()
    producer = await anext(producer_factory)

    try:
        app_container = build_container()

        app_container.override(
            ioc.Dependencies.kafka_producer,
            producer,
        )

        async with app_container.build_child_container(
                scope=Scope.REQUEST,
        ) as request_container:
            publisher = request_container.resolve(OutboxPublisher)
            print("Publishing run", flush=True)
            await publisher.run()

    finally:
        await producer_factory.aclose()


if __name__ == "__main__":
    asyncio.run(main())