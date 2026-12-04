from fastapi import APIRouter

from app.service import io_service

io_routes = APIRouter(prefix="/api/io", tags=["io"])


@io_routes.get("/inputs")
def get_inputs() -> dict:
    return {"inputs": io_service.get_inputs()}
