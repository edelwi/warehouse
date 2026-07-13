from http import HTTPStatus
from uuid import UUID

from app.exceptions.base import ApplicationError


class NotFoundError(ApplicationError):
    status_code = HTTPStatus.NOT_FOUND


class ConflictError(ApplicationError):
    status_code = HTTPStatus.CONFLICT


class BusinessRuleError(ApplicationError):
    status_code = HTTPStatus.BAD_REQUEST

class RoleNotFound(NotFoundError):
    def __init__(self, role_id: UUID | list[UUID]):
        super().__init__(f"Role not found: {role_id}")


class UserNotFound(NotFoundError):
    def __init__(self, user_id: UUID | list[UUID]):
        super().__init__(f"User not found: {user_id}")


class PermissionNotFound(NotFoundError):
    def __init__(self, permission: UUID | str | list[UUID] | list[str]):
        super().__init__(f"Permission not found: {permission}")


class UserAlreadyExists(ConflictError):
    def __init__(self, email: str):
        super().__init__(f"User '{email}' already exists")


class WeakPasswordError(BusinessRuleError):
    def __init__(self, errors: list[str]):
        super().__init__(
            "Password does not satisfy policy",
            extra={
                "errors": errors,
            },
        )