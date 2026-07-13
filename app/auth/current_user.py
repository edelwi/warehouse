from dataclasses import dataclass
from uuid import UUID

from app.enums.permission_code import PermissionCode


@dataclass(frozen=True, slots=True)
class CurrentUser:
    id: UUID
    email: str
    permissions: frozenset[PermissionCode]