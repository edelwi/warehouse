import typing

import fastapi
from modern_di_fastapi import FromDI

from app import models, schemas
from app.services import CardsService
from app.schemas import card

ROUTER: typing.Final = fastapi.APIRouter()


@ROUTER.get("/decks/{deck_id}/cards/")
async def list_cards(
    deck_id: int,
    cards_service: CardsService = FromDI(CardsService),
) -> card.Cards:
    objects = await cards_service.list_for_deck(deck_id)
    return card.Cards.from_models(objects)


@ROUTER.get("/cards/{card_id}/")
async def get_card(
    card_id: int,
    cards_service: CardsService = FromDI(CardsService),
) -> card.Card:
    instance = await cards_service.get_one(models.Card.id == card_id)
    return card.Card.model_validate(instance)


@ROUTER.post("/decks/{deck_id}/cards/")
async def create_cards(
    deck_id: int,
    data: list[card.CardCreate],
    cards_service: CardsService = FromDI(CardsService),
) -> card.Cards:
    objects = await cards_service.add_cards(deck_id, data)
    return card.Cards.from_models(objects)


@ROUTER.put("/decks/{deck_id}/cards/")
async def update_cards(
    deck_id: int,
    data: list[card.Card],
    cards_service: CardsService = FromDI(CardsService),
) -> card.Cards:
    objects = await cards_service.upsert_cards(deck_id, data)
    return card.Cards.from_models(objects)
