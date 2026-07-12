from uuid import UUID

from pydantic import EmailStr

from app.schemas import Base, Collection


from app.schemas.role import Role


class UserBase(Base):
    first_name: str
    last_name: str
    email: EmailStr
    description: str | None = None
    # roles: list[Role]

class UserCreate(UserBase):
    pass


class User(UserBase):
    id: UUID


class Users(Collection[User]):
    pass


class PaginatedUser(Base):
    items: list[User]
    total: int
    limit: int
    offset: int
