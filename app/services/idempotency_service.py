from typing import Callable, Awaitable
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.processed_event import ProcessedEventsService


class IdempotencyService:

    def __init__(
        self,
        *,
        processed_events: ProcessedEventsService,
        session: AsyncSession,
    ):
        self._session = session
        self._processed_events = processed_events

    async def execute(
        self,
        *,
        event_id: UUID,
        handler_name: str,
        callback: Callable[[], Awaitable[None]],
    ) -> None:
        # escalate all exceptions
        # it works within existing transaction
        if await self._processed_events.is_processed(
            event_id=event_id,
            handler_name=handler_name,
        ):
            return

        await callback()

        await self._processed_events.mark_processed(
            event_id=event_id,
            handler_name=handler_name,
        )

        await self._session.commit()