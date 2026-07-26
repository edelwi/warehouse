from dataclasses import dataclass
from typing import Any

from app.events.base import Event
from app.events.new_product import NewProductRecorded
from app.events.stock import StockMovementRecorded
from app.messaging.handlers.new_product import NewProductRecordedHandler
from app.messaging.handlers.stock import StockMovementRecordedHandler


@dataclass(frozen=True)
class EventRegistration:
    event_type: type[Event]
    handler_type: type[Any]


EVENTS = {
    "stock_movement_record": EventRegistration(
        event_type=StockMovementRecorded,
        handler_type=StockMovementRecordedHandler,
    ),
    "new_product_record": EventRegistration(
        event_type=NewProductRecorded,
        handler_type=NewProductRecordedHandler,
    )
}