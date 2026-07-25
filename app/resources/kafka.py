from aiokafka import AIOKafkaProducer, AIOKafkaConsumer

from app.settings import settings


async def create_kafka_producer():
    producer = AIOKafkaProducer(
        bootstrap_servers=settings.kafka_bootstrap_servers,
        client_id="warehouse-api",
    )

    await producer.start()

    try:
        yield producer
    finally:
        await producer.stop()


async def create_kafka_consumer(
    *,
    topic: str,
    group_id: str,
):
    consumer = AIOKafkaConsumer(
        topic,
        bootstrap_servers=settings.kafka_bootstrap_servers,
        group_id=group_id,
        auto_offset_reset="latest",
        enable_auto_commit=False,
    )

    await consumer.start()

    try:
        yield consumer
    finally:
        await consumer.stop()