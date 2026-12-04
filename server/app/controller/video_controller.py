from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response

from app.form.frequency.process_settings import ProcessSettings
from app.serde.json_response import CustomJSONResponse
from app.service import video_service

video_routes = APIRouter(prefix="/api/video", tags=["video"])


@video_routes.get("/stream/{source}")
def serve_video(source: str, request: Request) -> Response:
    """
    Serve a video file using the generate method from video_service.
    """
    try:
        return video_service.generate(source, request.headers.get("range"))
    except FileNotFoundError:
        raise HTTPException(404, "Video file not found")


@video_routes.post("/subtitles/{source}")
def get_subtitles(source: str, payload: dict | None = None) -> Response:
    """
    Serve subtitles for a video file using the generate method from video_service.
    Handle errors gracefully.
    """
    if not payload:
        raise HTTPException(400, "Invalid request: JSON body is required")

    process_settings = ProcessSettings.from_json(payload).with_word_check(False)

    # Generate subtitles using the video_service
    subtitles = video_service.generate_subtitles(source, process_settings)
    return CustomJSONResponse(content=subtitles)
