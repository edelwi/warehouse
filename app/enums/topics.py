from enum import StrEnum


class Topics(StrEnum):
    STOCK_EVENTS = "stock-events"
    STOCK_EVENTS_DLQ = "stock-events-dlq"