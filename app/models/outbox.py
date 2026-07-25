from datetime import datetime

import sqlalchemy as sa
from advanced_alchemy.base import UUIDv7AuditBase
from advanced_alchemy.types import DateTimeUTC
from sqlalchemy import orm

from typing import TYPE_CHECKING, Any
from sqlalchemy.dialects.postgresql import JSONB



class Outbox(UUIDv7AuditBase):
    __tablename__ = "outbox"
    __table_args__ = (
        sa.Index(
            "ix_outbox_unpublished",
            "published",
        ),
    )

    topic: orm.Mapped[str] = orm.mapped_column(sa.Unicode(255), nullable=False)
    partition_key: orm.Mapped[str] = orm.mapped_column(
        sa.Unicode(128),
        nullable=False,
    )
    event_type: orm.Mapped[str] = orm.mapped_column(sa.Unicode(255), nullable=False)
    event_data: orm.Mapped[dict[str, Any]] = orm.mapped_column(JSONB, nullable=False)
    published: orm.Mapped[bool] = orm.mapped_column(sa.Boolean, nullable=False, default=False)

    published_at: orm.Mapped[datetime.datetime | None] = orm.mapped_column(
        DateTimeUTC(timezone=True),
        nullable=True,
    )
