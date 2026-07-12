import typing

import fastapi
from modern_di_fastapi import FromDI

from app.schemas import deck
from app.services import DecksService

ROUTER: typing.Final = fastapi.APIRouter()


@ROUTER.get("/decks/")
async def list_decks(
    decks_service: DecksService = FromDI(DecksService),
) -> deck.Decks:
    objects = await decks_service.get_many()
    return deck.Decks.from_models(objects)


@ROUTER.get("/decks/{deck_id}/")
async def get_deck(
    deck_id: int,
    decks_service: DecksService = FromDI(DecksService),
) -> deck.DeckWithCards:
    instance = await decks_service.fetch_with_cards(deck_id)
    return deck.DeckWithCards.model_validate(instance)


@ROUTER.put("/decks/{deck_id}/")
async def update_deck(
    deck_id: int,
    data: deck.DeckCreate,
    decks_service: DecksService = FromDI(DecksService),
) -> deck.Deck:
    instance = await decks_service.update(data=data.model_dump(), item_id=deck_id)
    return deck.Deck.model_validate(instance)


@ROUTER.post("/decks/")
async def create_deck(
    data: deck.DeckCreate,
    decks_service: DecksService = FromDI(DecksService),
) -> deck.Deck:
    instance = await decks_service.create(data.model_dump())
    return deck.Deck.model_validate(instance)
