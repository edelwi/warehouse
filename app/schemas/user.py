from __future__ import annotations
from uuid import UUID

from pydantic import EmailStr, ConfigDict

from app.schemas import Base, Collection


class UserBase(Base):
    first_name: str
    last_name: str
    email: EmailStr
    description: str | None = None
    is_active: bool = True
    is_verified: bool = False

    model_config = ConfigDict(from_attributes=True)


class UserCreate(UserBase):
    password: str
    role_ids: list[UUID]


class UserUpdate(Base):
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr | None = None
    description: str | None = None
    is_active: bool | None = None
    is_verified: bool | None = None
    role_ids: list[UUID] | None = None


class UserPasswordUpdate(Base):
    current_password: str
    new_password: str


class UserPasswordReset(Base):  # for admin
    new_password: str


from app.schemas.role import Role


class User(UserBase):
    id: UUID
    roles: list[Role]


class Users(Collection[User]):
    pass


class UserBrief(Base):
    id: UUID
    first_name: str
    last_name: str

    model_config = ConfigDict(from_attributes=True)


class PaginatedUser(Base):
    items: list["User"]
    total: int
    limit: int
    offset: int


class UserRolesUpdate(Base):
    role_ids: list[UUID]

