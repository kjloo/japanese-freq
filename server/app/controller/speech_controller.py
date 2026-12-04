from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.form.speech.generate_form import GenerateForm
from app.module.logging_module import logger
from app.service.speech import tts_service
from app.service.speech.dataset_service import DatasetService
from app.service.speech.language_service import LanguageService

speech_routes = APIRouter(prefix="/api/speech", tags=["speech"])


@speech_routes.post("/generate")
def generate_speech(payload: dict):
    try:
        form = GenerateForm(payload)
    except ValueError as e:
        return JSONResponse({"error": str(e)}, status_code=400)

    try:
        return tts_service.generate_speech(form.to_dict())
    except ValueError as e:
        return JSONResponse({"error": str(e)}, status_code=400)
    except Exception as e:  # noqa: BLE001
        logger.error(
            f"speech_controller.py.generate_speech: TTS Generation failed: {e!s}"
        )
        return JSONResponse({"error": "Internal model error"}, status_code=500)


@speech_routes.get("/status")
def get_status() -> dict:
    return tts_service.get_tts_status()


@speech_routes.get("/characters")
def get_characters() -> dict:
    """Returns all character names together with their refs in a single response."""
    names = DatasetService.get_character_names()
    characters = []
    for name in names:
        refs = DatasetService.get_available_labels_for_name(name)
        characters.append({"name": name, "refs": refs})
    return {"characters": characters}


@speech_routes.get("/languages")
def get_supported_languages() -> dict[str, list[str]]:
    return {"languages": LanguageService.get_supported_languages()}
