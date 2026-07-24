import asyncio

from app.consumers.stock_events import StockEventsConsumer
from app.notifications import build_container
from app.resources.kafka import create_kafka_consumer


async def main():
    app_container = build_container()
    consumer_factory = create_kafka_consumer(
        topic="stock-events",
        group_id="notifications",
    )

    consumer = await anext(consumer_factory)

    try:
        await StockEventsConsumer(
            consumer=consumer,
            app_container=app_container,
        ).run()
    finally:
        await consumer_factory.aclose()


if __name__ == "__main__":
    asyncio.run(main())