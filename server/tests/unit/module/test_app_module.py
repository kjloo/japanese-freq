from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.module import app_module


def test_built_client_serves_known_browser_routes(tmp_path, monkeypatch):
    index = tmp_path / "index.html"
    index.write_text("<html>Japanese Tutor</html>")
    monkeypatch.setattr(app_module, "INDEX_FILE", index)
    app = FastAPI()
    app_module.register_all_blueprints(app)

    with TestClient(app) as client:
        for path in ("/", "/mine", "/chat", "/tts"):
            assert client.get(path).text == index.read_text()
        assert client.get("/api/missing").status_code == 404
