import asyncio

from socketio import AsyncServer

from app.module.logging_module import logger


class SocketModule:
    """
    Sync facade over socketio.AsyncServer.

    Services emit from worker threads; the real ASGI server lives on the
    uvicorn event loop, so emits are scheduled via run_coroutine_threadsafe.
    Emits are dropped (with a debug log) when no loop is running, e.g. in
    unit tests that never start the ASGI app.
    """

    def __init__(self):
        self.server = AsyncServer(async_mode="asgi", cors_allowed_origins="*")
        self._loop: asyncio.AbstractEventLoop | None = None

    def set_loop(self, loop: asyncio.AbstractEventLoop | None) -> None:
        self._loop = loop

    def emit(self, event: str, data=None, **kwargs) -> None:
        if self._loop is None or not self._loop.is_running():
            logger.debug(f"Dropping socket emit '{event}': no running event loop")
            return
        asyncio.run_coroutine_threadsafe(
            self.server.emit(event, data, **kwargs), self._loop
        )

    def on_event(self, event: str, handler=None, namespace: str | None = None):
        return self.server.on_event(event, handler, namespace)

    def on(self, event: str, handler=None, namespace: str | None = None):
        return self.server.on(event, handler, namespace)


socketio = SocketModule()
