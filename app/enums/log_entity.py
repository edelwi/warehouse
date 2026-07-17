from enum import StrEnum


class LogEntity(StrEnum):
    USER = "user"
    ROLE = "role"
    PERMISSION = "permission"

    PRODUCT = "product"
    WAREHOUSE = "warehouse"
    INVENTORY = "inventory"
    STOCK_MOVEMENT = "stock_movement"