import sqlalchemy as sa
from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm
from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from app.models.role import Role

class User(UUIDv7AuditBase):
    __tablename__ = "users"

    first_name: orm.Mapped[str] = orm.mapped_column(sa.String, nullable=False)
    last_name: orm.Mapped[str] = orm.mapped_column(sa.String, nullable=False)
    email: orm.Mapped[str] = orm.mapped_column(sa.String, nullable=False, unique=True)
    description: orm.Mapped[str | None] = orm.mapped_column(sa.String, nullable=True)
    role_id = orm.mapped_column(sa.ForeignKey("roles.id"), nullable=False)
    role: orm.Mapped["Role"] = orm.relationship(
        back_populates="users",
        lazy = "raise",
    )