import asyncio
from threading import Event
from unittest.mock import Mock

import pytest

from app.module.socket_module import SocketModule
from app.service import word_service


def test_ask_user_keeps_unknown_words_and_ignores_known_words(monkeypatch):
    socket = SocketModule()
    monkeypatch.setattr(word_service, "socketio", socket)
    update_ignore_list = Mock()
    monkeypatch.setattr(word_service, "_update_ignore_list", update_ignore_list)
    content = {
        "猫": {"frequency": 3, "definition": {"definition": "cat"}},
        "犬": {"frequency": 2, "definition": {"definition": "dog"}},
    }
    prompts = []

    def respond_to_prompt(event, data):
        assert event == "word_check"
        prompts.append(data)
        asyncio.run(
            socket.server._trigger_event(
                "word_response",
                "/",
                "client-sid",
                {"word": data["word"], "answer": data["word"] == "猫"},
            )
        )

    monkeypatch.setattr(socket, "emit", respond_to_prompt)
    response_event = Event()

    def wait_for_response():
        if not response_event.is_set():
            pytest.fail("Word Check response was lost")

    monkeypatch.setattr(response_event, "wait", wait_for_response)
    monkeypatch.setattr(word_service, "Event", lambda: response_event)

    assert word_service.ask_user(content) == {
        "犬": {"frequency": 2, "definition": {"definition": "dog"}}
    }
    assert prompts == [
        {"word": "猫", "frequency": 3, "definition": {"definition": "cat"}},
        {"word": "犬", "frequency": 2, "definition": {"definition": "dog"}},
    ]
    update_ignore_list.assert_called_once_with(["猫"])
