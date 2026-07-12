from typing import List

import sqlalchemy as sa
from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.user import User

class Role(UUIDv7AuditBase):
    __tablename__ = "roles"

    name: orm.Mapped[str] = orm.mapped_column(sa.String, nullable=False, unique=True)
    description: orm.Mapped[str | None] = orm.mapped_column(sa.String, nullable=True)
    users: orm.Mapped[list["User"]] = orm.relationship(
        back_populates="role"
    )