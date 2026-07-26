from datetime import datetime
from uuid import UUID

from app.events.base import Event
from app.models import Product


class NewProductRecorded(Event):
    event_type: str = "new_product_record"
    product_id: UUID

    @classmethod
    def from_model(
            cls,
            product: Product,
    ) -> "NewProductRecorded":
        return cls(
            product_id=product.id,
        )
