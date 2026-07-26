from enum import StrEnum


class Topics(StrEnum):
    STOCK_EVENTS = "stock-events"
    STOCK_EVENTS_DLQ = "stock-events-dlq"

    PRODUCT_EVENTS = "product-events"
    PRODUCT_EVENTS_DLQ = "product-events-dlq"