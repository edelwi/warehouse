from advanced_alchemy.repository import SQLAlchemyAsyncRepository

from app.models import deck


class DeckRepository(SQLAlchemyAsyncRepository[deck.Deck]):
    model_type = deck.Deck
