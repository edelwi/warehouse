from uuid import UUID

from pydantic import ConfigDict

from app.schemas import Base


class ProductShort(Base):
    id: UUID
    sku: str
    name: str

    model_config = ConfigDict(from_attributes=True)