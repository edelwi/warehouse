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


class RoleWithUsers(Role):
    users: list[User]


class Roles(Collection[Role]):
    pass
