import asyncio

from app.consumers.base import BaseKafkaConsumer
from app.enums.topics import Topics
from app.messaging.dlq_publisher import DeadLetterPublisher
from app.messaging.kafka_event_bus import KafkaEventBus
from app.notifications import build_container
from app.resources.kafka import create_kafka_consumer, create_kafka_producer


async def main():
    app_container = build_container()
    stock_events_consumer_factory = create_kafka_consumer(
        topic=Topics.STOCK_EVENTS,
        group_id="notifications",
    )
    new_product_consumer_factory = create_kafka_consumer(
        topic=Topics.PRODUCT_EVENTS,
        group_id="notifications",
    )
    producer_factory = create_kafka_producer()

    stock_events_consumer = await anext(stock_events_consumer_factory)
    new_product_consumer = await anext(new_product_consumer_factory)
    producer = await anext(producer_factory)
    try:
        event_bus = KafkaEventBus(
            producer=producer,
        )
        dlq_publisher = DeadLetterPublisher(
            event_bus=event_bus,
        )
        await asyncio.gather(
            BaseKafkaConsumer(
                consumer=stock_events_consumer,
                app_container=app_container,
                dlq_publisher=dlq_publisher,
            ).run(),
            BaseKafkaConsumer(
                consumer=new_product_consumer,
                app_container=app_container,
                dlq_publisher=dlq_publisher,
            ).run(),
        )
    finally:
        await producer_factory.aclose()
        await stock_events_consumer_factory.aclose()
        await new_product_consumer_factory.aclose()

if __name__ == "__main__":
    asyncio.run(main())