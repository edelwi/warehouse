from uuid import UUID

import sqlalchemy as sa
from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.user import User


class Log(UUIDv7AuditBase):
    __tablename__ = "logs"

    description: orm.Mapped[str] = orm.mapped_column(sa.String, nullable=False)
    user_id: orm.Mapped[UUID] = orm.mapped_column(sa.ForeignKey("users.id"), nullable=True)  # null for system operations
    user: orm.Mapped[User | None] = orm.relationship("User")