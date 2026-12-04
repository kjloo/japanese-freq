from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.module import app_module
from app.module.config.anki_config import AnkiConfig
from app.module.config.mongo_config import MongoConfig


def test_mongo_connection_accepts_environment_overrides(monkeypatch):
    monkeypatch.setenv("MONGO_HOST", "db")
    monkeypatch.setenv("MONGO_PORT", "27018")
    monkeypatch.setenv("MONGO_USER", "example")
    monkeypatch.setenv("MONGO_PASSWORD", "example")

    config = MongoConfig({"mongo": {"host": "localhost", "port": 27017}})

    assert (config.host, config.port, config.user, config.password) == (
        "db",
        27018,
        "example",
        "example",
    )


def test_anki_accepts_environment_override(monkeypatch):
    monkeypatch.setenv("ANKI_SERVER_URL", "http://anki:8765")

    assert AnkiConfig({}).get_server_url() == "http://anki:8765"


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
