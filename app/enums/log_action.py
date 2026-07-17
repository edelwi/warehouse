from enum import StrEnum


class LogAction(StrEnum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"

    RECEIPT = "receipt"
    ISSUE = "issue"
    TRANSFER = "transfer"
    ADJUSTMENT = "adjustment"

    LOGIN = "login"
    LOGOUT = "logout"

    GRANT = "grant"
    REVOKE = "revoke"