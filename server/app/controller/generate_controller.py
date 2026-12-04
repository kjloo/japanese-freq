from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.form.speech.generate_form import GenerateForm
from app.module.logging_module import logger
from app.service.speech import tts_service

generate_routes = APIRouter(prefix="/api/generate", tags=["generate"])


@generate_routes.post("/")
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
            f"generate_controller.py.generate_speech: TTS Generation failed: {e!s}"
        )
        return JSONResponse({"error": "Internal model error"}, status_code=500)


@generate_routes.get("/status")
def get_status() -> dict:
    return tts_service.get_tts_status()
