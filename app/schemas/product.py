from __future__ import annotations
import datetime
from uuid import UUID

from app.enums.product_unit import ProductUnit
from app.schemas import Base, Collection
from pydantic import ConfigDict, Field

from app.schemas.file import File


# from typing import TYPE_CHECKING
# if TYPE_CHECKING:
#     from app.models.file import File

class ProductBase(Base):
    sku: str
    barcode: str | None = None

    name: str
    description: str | None = None

    unit: ProductUnit

    internal_comment: str | None = None

    # image_path: str | None = None
    # video_path: str | None = None

    is_active: bool = True

    model_config = ConfigDict(from_attributes=True)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(Base):
    sku: str | None = None
    barcode: str | None = None

    name: str | None = None
    description: str | None = None

    unit: ProductUnit | None = None

    internal_comment: str | None = None

    # image_path: str | None = None
    # video_path: str | None = None
    # files: list[File] | None = Field(default_factory=list)

    is_active: bool | None = None


class Product(ProductBase):
    id: UUID
    files: list[File] = Field(default_factory=list)
    created_at: datetime.datetime
    updated_at: datetime.datetime | None


class Products(Collection[Product]):
    pass


class PaginatedProduct(Base):
    items: list[Product]
    total: int
    limit: int
    offset: int
