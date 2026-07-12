from functools import cached_property

import sqlalchemy as sa
from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm
from typing import TYPE_CHECKING, List

from app.models.role_to_user import role_to_user_table

if TYPE_CHECKING:
    from app.models.role import Role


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
    roles: orm.Mapped[list["Role"]] = orm.relationship(
        secondary=role_to_user_table,
        back_populates="users",
        lazy="raise",
    )

    @cached_property
    def permission_codes(self) -> frozenset[str]:
        return frozenset(
            permission.code
            for role in self.roles
            for permission in role.permissions
        )