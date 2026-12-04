import threading

from fastapi import APIRouter

from app.form.frequency.process_settings import ProcessSettings
from app.module.logging_module import logger
from app.module.socket_module import socketio
from app.service import frequency_service

frequency_routes = APIRouter(prefix="/api/frequency", tags=["frequency"])


@frequency_routes.post("/process")
def start_process(payload: dict) -> dict:
    process_settings = ProcessSettings.from_json(payload)
    word_check_sid = (
        payload.get("word_check_sid") if process_settings.word_check else None
    )
    if process_settings.word_check and (
        not isinstance(word_check_sid, str) or not socketio.is_connected(word_check_sid)
    ):
        raise ValueError("Word Check requires a connected socket.")

    logger.debug(f"Starting frequency process with inputs: {process_settings}")

    # Start the processing in a separate thread
    thread = threading.Thread(
        target=frequency_service.process_words, args=(process_settings, word_check_sid)
    )
    thread.start()

    return {"status": "started"}
