from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm
import sqlalchemy as sa
from typing import TYPE_CHECKING

from app.models.role_to_permission import role_to_permission_table

if TYPE_CHECKING:
    from app.models.role import Role

class Permission(UUIDv7AuditBase):
    __tablename__ = "permissions"

    code: orm.Mapped[str] = orm.mapped_column(
        sa.String(100),
        unique=True,
        nullable=False,
    )

    description: orm.Mapped[str | None] = orm.mapped_column(
        sa.String,
        nullable=True,
    )

    roles: orm.Mapped[list["Role"]] = orm.relationship(
        secondary=role_to_permission_table,
        back_populates="permissions",
        lazy="raise",
    )