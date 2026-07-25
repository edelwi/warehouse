from datetime import datetime
from decimal import Decimal
from uuid import UUID

from app.enums.stock_movement_operation import StockMovementOperation
from app.events.base import Event
from app.models import StockMovement


class StockMovementRecorded(Event):
    event_type: str = "stock_movement_record"
    movement_id: UUID
    product_id: UUID
    warehouse_id: UUID
    movement_type: StockMovementOperation
    quantity: Decimal
    created_at: datetime

    @classmethod
    def from_model(
            cls,
            movement: StockMovement,
    ) -> "StockMovementRecorded":
        return cls(
            movement_id=movement.id,
            product_id=movement.product_id,
            warehouse_id=movement.warehouse_id,
            movement_type=movement.operation,
            quantity=movement.quantity,
            created_at=movement.created_at,
        )