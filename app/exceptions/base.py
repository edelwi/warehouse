from http import HTTPStatus
from typing import Any


class ApplicationError(Exception):
    status_code = HTTPStatus.INTERNAL_SERVER_ERROR
    detail = "Internal server error"

    def __init__(
        self,
        detail: str | None = None,
        *,
        extra: dict[str, Any] | None = None,
    ):
        if detail is not None:
            self.detail = detail

        self.extra = extra or {}