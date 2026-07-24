from datetime import datetime
from decimal import Decimal
from uuid import UUID

from app.enums.stock_movement_operation import StockMovementOperation
from app.events.base import Event


class StockMovementRecorded(Event):
    movement_id: UUID
    product_id: UUID
    warehouse_id: UUID
    movement_type: StockMovementOperation
    quantity: Decimal
    created_at: datetime
