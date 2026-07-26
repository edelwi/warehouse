import asyncio
import uuid
from datetime import datetime

from modern_di import container

from app.enums.stock_movement_operation import StockMovementOperation
from app.enums.topics import Topics
from app.events.stock import StockMovementRecorded
from app.messaging.event_bus import EventBus

async def main():
    event_bus = container.resolve(EventBus)

    await event_bus.publish(
        partition_key="product-1",
        event=StockMovementRecorded(
            movement_id=uuid.uuid4(),
            product_id=uuid.uuid4(),
            warehouse_id=uuid.uuid4(),
            movement_type=StockMovementOperation.RECEIPT,
            quantity=10,
            created_at=datetime.datetime.now(),
        ),
        topic=Topics.STOCK_MOVEMENT,
    )


if __name__ == "__main__":
    asyncio.run(main())