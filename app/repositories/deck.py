from advanced_alchemy.repository import SQLAlchemyAsyncRepository
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from sqlalchemy import orm

from app.models import deck
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

class DecksRepository(SQLAlchemyAsyncRepositoryService[deck.Deck]):
    class BaseRepository(SQLAlchemyAsyncRepository[deck.Deck]):
        model_type = deck.Deck

    repository_type = BaseRepository

    async def fetch_with_cards(self, deck_id: int) -> deck.Deck:
        return await self.get_one(
            deck.Deck.id == deck_id,
            load=[orm.selectinload(deck.Deck.cards)],
        )
