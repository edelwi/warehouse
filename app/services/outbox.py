from datetime import datetime, timezone
from uuid import UUID

from advanced_alchemy.filters import LimitOffset
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService

from app import models
from app.enums.sort_direction import SortDirection
from app.enums.topics import Topics
from app.events.base import Event
from app.repositories.outbox import OutboxRepository
import sqlalchemy as sa

from app.settings import settings


class OutboxService(SQLAlchemyAsyncRepositoryService[models.Outbox]):

    repository_type = OutboxRepository

    def __init__(
        self,
        *,
        session,
        auto_commit: bool,
    ):
        super().__init__(
            session=session,
            auto_commit=auto_commit,
        )
        self.session = session

    async def store(
            self,
            *,
            topic: Topics,
            partition_key: str,
            event: Event,
    ) -> models.Outbox:
        outbox = models.Outbox(
            topic=topic.value,
            partition_key=partition_key,
            event_type=event.event_type,
            event_data=event.model_dump(mode="json"),
        )

        await self.repository.add(outbox)

        return outbox

    async def get_unpublished(
            self,
            *,
            limit: int = settings.outbox_batch_size,
    ) -> list[models.Outbox]:
        return await self.repository.list(
            models.Outbox.published==False,
            LimitOffset(limit=limit, offset=0),
            order_by=[
                (
                    "created_at",
                    SortDirection.ASC,
                ),
            ],
        )

    # async def mark_published(
    #         self,
    #         *,
    #         outbox_id: UUID,
    # ) -> None:
    #     outbox = await self.repository.get(outbox_id)
    #     outbox.published_at = datetime.now(timezone.utc)
    #     await self.repository.update(outbox)

    async def mark_published(
            self,
            *,
            outbox_id: UUID,
    ) -> None:
        await self.repository.mark_published(
            outbox_id=outbox_id,
            published_at=datetime.now(timezone.utc),
        )
