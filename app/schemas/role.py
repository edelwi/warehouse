import datetime
from uuid import UUID


from app.schemas import Base, Collection


from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.schemas.user import User


class RoleBase(Base):
    name: str
    description: str | None = None



class RoleCreate(RoleBase):
    pass


class Role(RoleBase):
    id: UUID
    created_at: datetime.datetime
    updated_at: datetime.datetime | None


class RoleWithUsers(Role):
    users: list[User]


class Roles(Collection[Role]):
    pass


class PaginatedRole(Base):
    items: list[Role]
    total: int
    limit: int
    offset: int
