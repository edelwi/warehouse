from uuid import UUID

import sqlalchemy as sa
from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm

from typing import TYPE_CHECKING, Any
from sqlalchemy.dialects.postgresql import JSONB
from app.enums.log_action import LogAction
from app.enums.log_entity import LogEntity

if TYPE_CHECKING:
    from app.models.user import User


class Log(UUIDv7AuditBase):
    __tablename__ = "logs"
    __table_args__ = (
        sa.Index("ix_logs_created_at", "created_at"),
        sa.Index("ix_logs_user_created_at", "user_id", "created_at"),
        sa.Index("ix_logs_entity", "entity", "entity_id"),
    )
    
    description: orm.Mapped[str] = orm.mapped_column(sa.UnicodeText, nullable=False)
    user_id: orm.Mapped[UUID] = orm.mapped_column(sa.ForeignKey("users.id"), nullable=True)  # null for system operations
    user: orm.Mapped[User | None] = orm.relationship("User", lazy="raise",)
    action: orm.Mapped[LogAction | None] = orm.mapped_column(sa.Unicode(32), nullable=True)
    entity: orm.Mapped[LogEntity | None] = orm.mapped_column(sa.Unicode(32), nullable=True)
    entity_id: orm.Mapped[UUID | None] = orm.mapped_column(sa.UUID, nullable=True)
    details: orm.Mapped[dict[str, Any] | None] = orm.mapped_column(JSONB, nullable=True)