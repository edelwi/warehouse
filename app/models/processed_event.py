import datetime
from uuid import UUID

from advanced_alchemy.base import UUIDv7AuditBase
from advanced_alchemy.types import DateTimeUTC
from sqlalchemy import orm
import sqlalchemy as sa


class ProcessedEvent(UUIDv7AuditBase):
    __tablename__ = "processed_events"
    __table_args__ = (
        sa.UniqueConstraint(
            "event_id",
            "handler_name",
            name="uq_event_id__handler_name",
        ),
    )

    event_id: orm.Mapped[UUID] = orm.mapped_column(sa.UUID, nullable=False)
    handler_name: orm.Mapped[str | None] = orm.mapped_column(
        sa.Unicode(255), nullable=False
    )