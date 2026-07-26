from typing import TYPE_CHECKING
from uuid import UUID

from advanced_alchemy.exceptions import IntegrityError
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from advanced_alchemy.utils.sync_tools import await_

from app import models
from app.repositories.processed_event import ProcessedEventRepository

if TYPE_CHECKING:
    pass

class ProcessedEventsService(SQLAlchemyAsyncRepositoryService[models.ProcessedEvent]):

    repository_type = ProcessedEventRepository

    async def is_processed(
            self,
            *,
            event_id: UUID,
            handler_name: str,
    ) -> bool:
        return await self.repository.exists(event_id=event_id, handler_name=handler_name)

    async def mark_processed(
            self,
            *,
            event_id: UUID,
            handler_name: str,
    ) -> models.ProcessedEvent | None:
        try:
            created = await self.create(
                models.ProcessedEvent(
                    event_id=event_id,
                    handler_name=handler_name,
                )
            )
        except IntegrityError:
            print(f"IntegrityError for {event_id=} {handler_name=}")
            return None
        return created