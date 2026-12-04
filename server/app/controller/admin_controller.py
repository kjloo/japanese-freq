from fastapi import APIRouter

admin_routes = APIRouter(tags=["admin"])


@admin_routes.get("/health")
def health_check() -> dict:
    """
    Health check endpoint to verify if the server is running.
    Returns a JSON response indicating the server status.
    """
    return {"status": "healthy"}
