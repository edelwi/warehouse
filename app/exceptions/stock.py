from decimal import Decimal
from http import HTTPStatus
from uuid import UUID

from app.exceptions import ApplicationError


class InsufficientInventory(ApplicationError):
    status_code = HTTPStatus.BAD_REQUEST

    def __init__(
        self,
        warehouse_id: UUID,
        product_id: UUID,
        available: Decimal,
        requested: Decimal,
    ):
        super().__init__(
            f"Insufficient inventory: warehouse={warehouse_id}, "
            f"product={product_id}, available={available}, requested={requested}"
        )