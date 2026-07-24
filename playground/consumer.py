import asyncio

from aiokafka import AIOKafkaConsumer


TOPIC = "stock-events-2"


async def main():
    consumer = AIOKafkaConsumer(
        TOPIC,
        bootstrap_servers="kafka:9092",
        group_id="group-a",
        auto_offset_reset="earliest",
        enable_auto_commit=False,
    )
    NAME = "B"
    print("Starting consumer...")
    await consumer.start()

    try:
        async for message in consumer:
            print("-" * 60)
            print(f"Topic:      {message.topic}")
            print(f"Partition:  {message.partition}")
            print(f"Offset:     {message.offset}")
            print(f"Key:        {message.key}")
            print(f"Value:      {message.value.decode()}")
            print(f"Timestamp:  {message.timestamp}")
            print(f"Consumer id: {id(consumer)}")
            print(f"[{NAME}] Partition={message.partition}, Offset={message.offset}")

    finally:
        print("Stopping consumer...")
        await consumer.stop()


if __name__ == "__main__":
    asyncio.run(main())