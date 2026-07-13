from datetime import datetime
from uuid import UUID

from advanced_alchemy.base import UUIDv7AuditBase
from sqlalchemy import orm
import sqlalchemy as sa
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app.models.user import User

class RefreshToken(UUIDv7AuditBase):
    __tablename__ = "refresh_tokens"

    user_id: orm.Mapped[UUID] = orm.mapped_column(
        sa.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    jti: orm.Mapped[UUID] = orm.mapped_column(
        nullable=False,
        unique=True,
        index=True,
    )

    token_hash: orm.Mapped[str] = orm.mapped_column(
        sa.String(64),
        nullable=False,
        unique=True,
    )

    expires_at: orm.Mapped[datetime] = orm.mapped_column(
        nullable=False,
        index=True,
    )

    revoked_at: orm.Mapped[datetime | None] = orm.mapped_column(
        nullable=True,
    )

    user: orm.Mapped[User] = orm.relationship(
        lazy="raise",
    )