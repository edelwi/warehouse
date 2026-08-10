from uuid import UUID

from pydantic import BaseModel, Field

from app.enums.product_sort import ProductSort
from app.enums.product_unit import ProductUnit
from app.enums.sort_direction import SortDirection


class GetProductRequest(BaseModel):
    product_id: UUID = Field(
        description="Unique identifier of the product whose information should be returned.",
    )


class CreateProductRequest(BaseModel):
    sku: str = Field(..., description="SKU of the product.")
    barcode: str | None = Field(None, description="Barcode of the product.")
    name: str = Field(..., description="Name of the product.")
    description: str | None = Field(None, description="Description of the product.")
    unit: ProductUnit = Field(..., description="Unit of the product.")
    internal_comment: str | None = Field(None, description="Internal comment of the product.")
    is_active: bool = Field(True, description="Whether the product is active.")


class ListProductsRequest(BaseModel):
    limit: int = Field(
        100,
        description="Maximum number of products to return. "
        "Must be between 0 and 200.",
        ge=0,
        le=200,
    )
    offset: int = Field(
        0,
        description="Number of products to skip before returning results.",
        ge=0,
    )
    sort: ProductSort = Field(
        ProductSort.NAME,
        description="Product field used for sorting.",
    )
    direction: SortDirection = Field(
        SortDirection.ASC,
        description="Sorting direction.",
    )
