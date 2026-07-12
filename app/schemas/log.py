from __future__ import annotations
import datetime
from uuid import UUID


from app.schemas import Base, Collection


from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.schemas.user import User


class LogBase(Base):
    description: str | None = None


class LogCreate(LogBase):
    pass


class Log(LogBase):
    id: UUID
    created_at: datetime.datetime
    updated_at: datetime.datetime | None


class LogWithUser(Log):
    user: User


class Logs(Collection[Log]):
    pass


class PaginatedLog(Base):
    items: list[Log]
    total: int
    limit: int
    offset: int
