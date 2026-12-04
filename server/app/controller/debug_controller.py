from fastapi import APIRouter

from app.module.logging_module import logger

debug_routes = APIRouter(prefix="/api/debug", tags=["debug"])


class Foo:
    def __init__(self):
        self.a: int = 4
        self.b: str = "hello"
        self.c: dict[int, str] = {1: "one", 2: "two"}

    def to_dict(self):
        logger.debug("Converting Foo to JSON")
        return {"a": self.a, "b": self.b, "c": self.c}


@debug_routes.get("/serde")
def get_inputs():
    logger.debug("Received request for /api/debug/serde")
    return Foo()


@debug_routes.get("/fail")
def get_foo_by_id():
    raise ValueError("This is a test error")
