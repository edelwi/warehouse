from enum import StrEnum


class InventorySort(StrEnum):
    PRODUCT = "product_id"
    WAREHOUSE = "warehouse_id"
    QUANTITY = "quantity"
    RESERVED = "reserved"
    AVAILABLE = "available"
    UPDATED = "updated_at"