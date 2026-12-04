from app.module.config.anki_config import AnkiConfig


def test_anki_accepts_environment_override(monkeypatch):
    monkeypatch.setenv("ANKI_SERVER_URL", "http://anki:8765")

    assert AnkiConfig({}).get_server_url() == "http://anki:8765"
