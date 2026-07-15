from __future__ import annotations
from uuid import UUID

from pydantic import ConfigDict

from app.enums.permission_code import PermissionCode
from app.schemas import Base, Collection


class PermissionBase(Base):
    code: PermissionCode
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)


class PermissionCreate(PermissionBase):
    pass

class PermissionUpdate(Base):
    # code: str | None = None
    description: str | None = None

class Permission(PermissionBase):
    id: UUID


class Permissions(Collection[Permission]):
    pass


class PaginatedPermission(Base):
    items: list[Permission]
    total: int
    limit: int
    offset: int
