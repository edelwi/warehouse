import sqlalchemy as sa
from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm
from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from app.models.role import Role
    from uuid import UUID


class User(UUIDv7AuditBase):
    __tablename__ = "users"

    first_name: orm.Mapped[str] = orm.mapped_column(sa.String, nullable=False)
    last_name: orm.Mapped[str] = orm.mapped_column(sa.String, nullable=False)
    email: orm.Mapped[str] = orm.mapped_column(sa.String, nullable=False, unique=True)
    description: orm.Mapped[str | None] = orm.mapped_column(sa.String, nullable=True)
    password_hash: orm.Mapped[str] = orm.mapped_column(
        sa.String(255),
        nullable=False,
        server_default=sa.text("'$argon2id$v=19$m=65536,t=3,p=4$HbKG3My5IvsKf1JcYqtjRQ$yUjKL92b9+rJQFmI1GnTckcHJ8cfLYGSa3WmDRkeHd4'"),  # random
    )
    is_active: orm.Mapped[bool] = orm.mapped_column(
        sa.Boolean,
        nullable=False,
        server_default=sa.true(),
    )
    is_verified: orm.Mapped[bool] = orm.mapped_column(
        sa.Boolean,
        nullable=False,
        server_default=sa.false(),
    )
    role_id = orm.mapped_column(sa.ForeignKey("roles.id"), nullable=False)
    role: orm.Mapped["Role"] = orm.relationship(
        back_populates="users",
        lazy="raise",
    )