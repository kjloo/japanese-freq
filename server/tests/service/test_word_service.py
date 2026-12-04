import asyncio
from queue import Queue
from unittest.mock import Mock

from app.service import word_service


def test_ask_user_keeps_unknown_words_and_ignores_known_words(monkeypatch):
    socket = word_service.socketio
    update_ignore_list = Mock()
    monkeypatch.setattr(word_service, "_update_ignore_list", update_ignore_list)
    content = {
        "猫": {"frequency": 3, "definition": {"definition": "cat"}},
        "犬": {"frequency": 2, "definition": {"definition": "dog"}},
    }
    prompts = []

    def send_response(sid, word, answer):
        asyncio.run(
            socket.server._trigger_event(
                "word_response", "/", sid, {"word": word, "answer": answer}
            )
        )

    def respond_to_prompt(event, data, *, to):
        assert event == "word_check"
        assert to == "client-sid"
        prompts.append(data)
        if data["word"] == "猫":
            send_response("other-client", "猫", True)
            send_response("client-sid", "unprompted", True)
            send_response("client-sid", "猫", "yes")
            update_ignore_list.assert_not_called()
        send_response("client-sid", data["word"], data["word"] == "猫")

    monkeypatch.setattr(socket, "emit", respond_to_prompt)

    class NonBlockingQueue(Queue):
        def get(self, block=True, timeout=None):
            return super().get(block=False)

    monkeypatch.setattr(word_service, "Queue", NonBlockingQueue)

    assert word_service.ask_user(content, "client-sid") == {
        "犬": {"frequency": 2, "definition": {"definition": "dog"}}
    }
    assert prompts == [
        {"word": "猫", "frequency": 3, "definition": {"definition": "cat"}},
        {"word": "犬", "frequency": 2, "definition": {"definition": "dog"}},
    ]
    send_response("client-sid", "unprompted", True)
    update_ignore_list.assert_called_once_with(["猫"])
