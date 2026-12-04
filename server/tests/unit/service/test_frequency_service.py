from unittest.mock import Mock, call

from app.form.frequency.process_settings import ProcessSettings
from app.service import frequency_service


def test_process_words_completes_word_check_after_all_inputs(monkeypatch):
    sources = [Mock(get_name=Mock(return_value=name)) for name in ("first", "second")]
    monkeypatch.setattr(frequency_service.file_manager, "source_content", sources)
    monkeypatch.setattr(frequency_service, "_analyze_content", Mock(return_value={}))
    monkeypatch.setattr(frequency_service.io_service, "write_to_json", Mock())
    calls = Mock()
    calls.ask_user.return_value = {}
    monkeypatch.setattr(frequency_service.word_service, "ask_user", calls.ask_user)
    monkeypatch.setattr(frequency_service.socketio, "emit", calls.emit)

    frequency_service.process_words(
        ProcessSettings.from_json({"inputs": ["first", "second"]}), "client-sid"
    )

    relevant_calls = [
        recorded
        for recorded in calls.mock_calls
        if recorded[0] == "ask_user" or recorded.args[0] == "word_check_complete"
    ]
    assert relevant_calls == [
        call.ask_user({}, "client-sid"),
        call.ask_user({}, "client-sid"),
        call.emit("word_check_complete", {}),
    ]


def test_process_video_without_word_check_does_not_emit_completion(monkeypatch):
    monkeypatch.setattr(
        frequency_service.file_manager, "get_video_by_name", Mock(return_value=Mock())
    )
    monkeypatch.setattr(frequency_service, "_analyze_content", Mock(return_value={}))
    emit = Mock()
    monkeypatch.setattr(frequency_service.socketio, "emit", emit)

    assert (
        frequency_service.process_video(
            ProcessSettings.from_json({"inputs": ["video"], "word_check": False})
        )
        == {}
    )
    emit.assert_not_called()
