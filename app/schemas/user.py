from uuid import UUID

from pydantic import EmailStr, ConfigDict

from app.schemas import Base, Collection


from app.schemas.role import Role


class UserBase(Base):
    first_name: str
    last_name: str
    email: EmailStr
    description: str | None = None
    is_active: bool
    is_verified: bool

    model_config = ConfigDict(from_attributes=True)


class UserCreate(UserBase):
    role_id: UUID


class User(UserBase):
    id: UUID
    role: Role


class Users(Collection[User]):
    pass


class PaginatedUser(Base):
    items: list[User]
    total: int
    limit: int
    offset: int
