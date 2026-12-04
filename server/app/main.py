import socketio

from app.module.app_module import app, register_all_blueprints
from app.module.socket_module import socketio as socket_module

register_all_blueprints(app)

# Wrap FastAPI with the Socket.IO ASGI app: requests under /socket.io/ are
# handled by python-socketio, everything else falls through to FastAPI.
app = socketio.ASGIApp(socket_module.server, other_asgi_app=app)
