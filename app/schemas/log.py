from __future__ import annotations
import datetime
from uuid import UUID

from app.enums.log_action import LogAction
from app.enums.log_entity import LogEntity
from app.schemas import Base, Collection


from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from app.schemas.user import User


class LogBase(Base):
    user_id: UUID | None
    description: str
    action: LogAction
    entity: LogEntity
    description: str | None = None
    action: LogAction | None
    entity: LogEntity | None
    entity_id: UUID | None
    details: dict[str, Any] | None


class LogCreate(LogBase):
    user_id: UUID
    description: str
    action: LogAction
    entity: LogEntity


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
