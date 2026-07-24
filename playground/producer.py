import asyncio
import pprint

from aiokafka import AIOKafkaProducer


async def main():
    producer = AIOKafkaProducer(
        bootstrap_servers="kafka:9092",
    )
    keys = [
        "product-1",
        "product-2",
        "product-3",
        "product-4",
        "product-5",
    ]
    print("Start producer.")
    await producer.start()

    for key in keys:
        print("Send message to kafka.")
        k_response = await producer.send_and_wait(
            "stock-events-2",
            key=bytes(key, "utf-8"),
            value=b"hello kafka"
        )
        print(f"Got response for {key=} {k_response}.")


    print("Stop producer.")
    await producer.stop()


if __name__ == '__main__':
    asyncio.run(main())