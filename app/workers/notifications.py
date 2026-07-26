import asyncio

from app.consumers.stock_events import StockEventsConsumer
from app.messaging.dlq_publisher import DeadLetterPublisher
from app.messaging.kafka_event_bus import KafkaEventBus
from app.notifications import build_container
from app.resources.kafka import create_kafka_consumer, create_kafka_producer


async def main():
    app_container = build_container()
    consumer_factory = create_kafka_consumer(
        topic="stock-events",
        group_id="notifications",
    )
    producer_factory = create_kafka_producer()

    consumer = await anext(consumer_factory)
    producer = await anext(producer_factory)
    try:
        event_bus = KafkaEventBus(
            producer=producer,
        )
        dlq_publisher = DeadLetterPublisher(
            event_bus=event_bus,
        )
        await StockEventsConsumer(
            consumer=consumer,
            app_container=app_container,
            dlq_publisher=dlq_publisher,
        ).run()
    finally:
        await producer_factory.aclose()
        await consumer_factory.aclose()

if __name__ == "__main__":
    asyncio.run(main())