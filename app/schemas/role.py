from __future__ import annotations
import datetime
from uuid import UUID

from pydantic import ConfigDict

from app.schemas import Base, Collection
from app.schemas.permission import Permission


class RoleBase(Base):
    name: str
    description: str | None = None
    permissions: list[Permission]

    model_config = ConfigDict(from_attributes=True)


class RoleCreate(Base):
    name: str
    description: str | None = None
    permission_ids: list[UUID]


class RoleUpdate(Base):
    name: str | None = None
    description: str | None = None
    permission_ids: list[UUID] | None = None

class Role(RoleBase):
    id: UUID
    permissions: list[Permission]
    created_at: datetime.datetime
    updated_at: datetime.datetime | None


class RoleBrief(Base):
    id: UUID
    name: str
    description: str | None


from app.schemas.user import User


class RoleWithUsers(Role):
    users: list[User]


class Roles(Collection[Role]):
    pass


class PaginatedRole(Base):
    items: list[RoleBrief]
    total: int
    limit: int
    offset: int


class RolePermissionsUpdate(Base):
    permission_ids: list[UUID]
