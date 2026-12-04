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
