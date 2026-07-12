from typing import List

import sqlalchemy as sa
from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm

from typing import TYPE_CHECKING

from app.models.role_to_user import role_to_user_table
from app.models.role_to_permission import role_to_permission_table

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.permission import Permission


class Role(UUIDv7AuditBase):
    __tablename__ = "roles"

    name: orm.Mapped[str] = orm.mapped_column(sa.String, nullable=False, unique=True)
    description: orm.Mapped[str | None] = orm.mapped_column(sa.String, nullable=True)
    users: orm.Mapped[list["User"]] = orm.relationship(
        secondary=role_to_user_table,
        back_populates="roles",
        lazy="raise",
    )

    permissions: orm.Mapped[list["Permission"]] = orm.relationship(
        secondary=role_to_permission_table,
        back_populates="roles",
        lazy="raise",
    )