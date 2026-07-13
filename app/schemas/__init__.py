from typing import Iterable, Self

import pydantic
from pydantic import BaseModel

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

class Base(BaseModel):
    model_config = pydantic.ConfigDict(from_attributes=True)


class Collection[T: Base](Base):
    items: list[T]

    @classmethod
    def from_models(cls, objects: Iterable[object]) -> Self:
        return cls.model_validate({"items": list(objects)})

from .deck import Deck, DeckBase, DeckCreate, DeckWithCards
from .card import Card, Cards, CardCreate, CardBase
from .log import Log, LogBase, LogCreate, LogWithUser, PaginatedLog
from .auth import TokenPayload
