import threading

from fastapi import APIRouter

from app.form.frequency.process_settings import ProcessSettings
from app.module.logging_module import logger
from app.service import frequency_service

frequency_routes = APIRouter(prefix="/api/frequency", tags=["frequency"])


@frequency_routes.post("/process")
def start_process(payload: dict) -> dict:
    process_settings = ProcessSettings.from_json(payload)

    logger.debug(f"Starting frequency process with inputs: {process_settings}")

    # Start the processing in a separate thread
    thread = threading.Thread(
        target=frequency_service.process_words, args=(process_settings,)
    )
    thread.start()

    return {"status": "started"}
