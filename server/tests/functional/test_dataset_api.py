"""Functional tests for the dataset API: route -> DatasetService -> train.jsonl."""

import json

import pytest

from app.service.speech.dataset_service import DatasetService


@pytest.fixture
def dataset(tmp_path, monkeypatch):
    jsonl = tmp_path / "train.jsonl"
    monkeypatch.setattr(DatasetService, "JSONL_PATH", str(jsonl))
    monkeypatch.setattr(DatasetService, "_cache_mtime", None)
    return jsonl


def test_get_characters_returns_names_with_refs(client, dataset):
    entries = [
        {"name": "Yui", "label": "happy", "audio": "yui_happy.wav"},
        {"name": "Yui", "label": "calm", "audio": "yui_calm.wav"},
        {"name": "Ken", "label": "calm", "audio": "ken_calm.wav"},
    ]
    dataset.write_text("\n".join(json.dumps(e) for e in entries) + "\n")

    response = client.get("/api/dataset/characters")

    assert response.status_code == 200
    assert response.json() == {
        "characters": [
            {"name": "Ken", "refs": ["calm"]},
            {"name": "Yui", "refs": ["calm", "happy"]},
        ]
    }


def test_get_characters_without_dataset_is_empty(client, dataset):
    response = client.get("/api/dataset/characters")

    assert response.status_code == 200
    assert response.json() == {"characters": []}
