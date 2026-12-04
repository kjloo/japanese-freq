from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.form.anki.anki_card_form import AnkiCardForm
from app.form.anki.anki_settings_form import AnkiSettingsForm
from app.mapper import mongo_json_mapper
from app.module.config_module import config
from app.module.logging_module import logger
from app.service.anki import anki_service, anki_settings_service

anki_routes = APIRouter(prefix="/api/anki", tags=["anki"])


@anki_routes.get("/decks")
def get_decks() -> dict:
    return {"decks": anki_service.get_deck_names()}


@anki_routes.get("/models")
def get_models() -> dict:
    logger.debug("Fetching Anki models")
    models = anki_service.get_model_names()
    logger.debug(f"Retrieved models: {models}")
    return {"models": models}


@anki_routes.get("/models/{model_id}/fields")
def get_model_fields(model_id: int) -> dict:
    return {"fields": anki_service.get_model_fields(model_id)}


@anki_routes.get("/decks/{deck_id}/cards")
def get_cards_in_deck(deck_id: int) -> dict:
    cards = anki_service.get_cards_in_deck(deck_id, config.ANKI_FIELD_NAME)
    return {"cards": cards}


@anki_routes.post("/decks/{deck_id}/cards")
def create_card_in_deck(deck_id: int, payload: dict) -> dict:
    form = AnkiCardForm(deck_id, payload)
    resp = anki_service.create_card_in_deck(form.to_req())
    return {"note": resp}


@anki_routes.get("/configs/fields")
def get_anki_config_fields() -> dict:
    return {"fields": anki_settings_service.get_anki_config_fields()}


@anki_routes.get("/configs")
def get_anki_configs() -> dict:
    configs = anki_settings_service.get_anki_configs()
    return {"configs": [mongo_json_mapper.serialize_config(c) for c in configs]}


@anki_routes.get("/configs/{config_id}")
def get_anki_config(config_id: str):
    anki_config = anki_settings_service.get_anki_config(config_id)
    if not anki_config:
        return JSONResponse({"error": "Configuration not found"}, status_code=404)
    return {"config": mongo_json_mapper.serialize_config(anki_config)}


@anki_routes.post("/configs")
def save_anki_config(payload: dict) -> dict:
    form = AnkiSettingsForm(payload)
    anki_settings_service.save_anki_config(form.to_model())
    return {"message": "Anki configuration saved successfully."}
