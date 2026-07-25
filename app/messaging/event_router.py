from dataclasses import dataclass
from typing import Any

from app.events.base import Event
from app.events.stock import StockMovementRecorded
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
}