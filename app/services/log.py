from typing import Sequence
from typing import TYPE_CHECKING


from advanced_alchemy.filters import LimitOffset
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService

from app import models
from app.repositories.log import LogRepository
from app.schemas import log

if TYPE_CHECKING:
    from uuid import UUID

class LogsService(SQLAlchemyAsyncRepositoryService[models.Log]):

    repository_type = LogRepository

    async def list_logs_paged(
            self,
            *,
            limit: int = 20,
            offset: int = 0,
    ):
        return await self.get_many_and_count(
            LimitOffset(limit=limit, offset=offset),
        )

    async def add_log(self, logs: list[log.LogCreate]) -> Sequence[models.Log]:
        return await self.create_many([models.Log(**_log.model_dump()) for _log in logs])


    async def require(self, log_id: UUID) -> log.Log:
        return await self.get_one(
            models.Log.id == log_id,
        )

    async def audit(self, data: log.LogCreate) -> log.Log:
        return await self.create(
            data=data.model_dump()
        )