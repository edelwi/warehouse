from enum import StrEnum

class StockMovementOperation(StrEnum):
    RECEIPT = "receipt"
    ISSUE = "issue"
    TRANSFER = "transfer"
    ADJUSTMENT = "adjustment"

# class StockMovementOperation(StrEnum):
#     IN = "in"
#     OUT = "out"
