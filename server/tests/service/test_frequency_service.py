import json
import logging
from unittest.mock import Mock, call

import ffmpeg

from app.form.frequency.process_settings import ProcessSettings
from app.model.content.text_content import TextContent
from app.model.content.video_content import VideoContent
from app.model.content.video_downloader import VideoDownloader
from app.model.frequency.word_entry import WordEntry
from app.model.japanese_content import JapaneseContent
from app.model.short_def import ShortDef
from app.module.logging_module import logger
from app.service import frequency_service, word_service


def test_analyze_content_ranks_counts_and_filters(monkeypatch):
    first = JapaneseContent("猫と猫、子猫、犬")
    second = JapaneseContent("猫、犬")
    words = {
        first.sentence: ["猫", "猫", "子猫", "犬", "の"],
        second.sentence: ["猫", "犬"],
    }
    monkeypatch.setattr(frequency_service.subtitle_service, "get_base_words", words.get)
    definition = ShortDef("cat", "猫", "ねこ", "neko")
    lookup = Mock(side_effect={"猫": definition, "犬": None, "子猫": None}.get)
    monkeypatch.setattr(frequency_service.dictionary, "short_lookup", lookup)

    settings = ProcessSettings(["input"], False, 2, False, 1)
    entries = frequency_service._analyze_content([first, second], {"の"}, settings)

    assert list(entries) == ["猫", "犬"]
    assert isinstance(entries["猫"], WordEntry)
    assert entries["猫"].definition is definition
    assert entries["猫"].frequency == 3
    assert entries["猫"].content == [first, first, second]
    assert entries["犬"].to_dict()["definition"] is False
    assert lookup.call_args_list == [call("猫"), call("子猫"), call("犬")]

    require_definition = ProcessSettings(["input"], False, 2, True, 1)
    assert list(
        frequency_service._analyze_content([first, second], {"の"}, require_definition)
    ) == ["猫"]
    long_words = ProcessSettings(["input"], False, 1, False, 2)
    assert list(
        frequency_service._analyze_content([first, second], {"の"}, long_words)
    ) == ["子猫"]


def test_text_export_keeps_legacy_sentence_keys(tmp_path, monkeypatch):
    (tmp_path / "source.txt").write_text("猫。猫。犬。", encoding="utf-8")
    source = TextContent(str(tmp_path), str(tmp_path / "output"), "source.txt")
    monkeypatch.setattr(frequency_service.file_manager, "source_content", [source])
    monkeypatch.setattr(word_service, "get_ignore_list", set)
    monkeypatch.setattr(frequency_service.dictionary, "short_lookup", lambda _: None)

    frequency_service.process_words(
        ProcessSettings([source.get_name()], False, 1, False, 1)
    )

    with open(source.get_output_file(), encoding="utf-8") as output:
        exported = json.load(output)
    assert list(exported) == ["猫", "犬"]
    assert exported["猫"] == {
        "frequency": 2,
        "definition": False,
        "sentences": [
            {"sentence": "猫。", "start_time": None, "end_time": None, "audio": None}
        ]
        * 2,
    }


def test_subtitle_response_and_media_export_keep_their_shapes(
    client, tmp_path, monkeypatch
):
    (tmp_path / "source.vtt").write_text(
        "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n猫。\n\n", encoding="utf-8"
    )
    (tmp_path / "source.offset").write_text("00:00:00.000", encoding="utf-8")
    source = VideoContent(
        str(tmp_path),
        str(tmp_path / "output"),
        "source.vtt",
        "source.mp4",
        "source.offset",
    )
    monkeypatch.setattr(frequency_service.file_manager, "source_content", [source])
    monkeypatch.setattr(word_service, "get_ignore_list", set)
    monkeypatch.setattr(frequency_service.dictionary, "short_lookup", lambda _: None)
    extract = Mock()
    monkeypatch.setattr(source.video_downloader, "extract", extract)
    settings = ProcessSettings([source.get_name()], False, 1, False, 1)

    response = client.post(
        f"/api/video/subtitles/{source.get_name()}",
        json={"inputs": settings.inputs, "freq_min": settings.freq_min},
    )

    assert response.status_code == 200
    content = response.json()["content"]["猫"]
    assert set(content) == {"frequency", "definition", "content"}
    assert content["frequency"] == 1
    assert content["definition"] is False
    sentence = content["content"][0]
    assert sentence["sentence"] == "猫。"
    assert sentence["start_time"] == "00:00:01.000"
    assert sentence["end_time"] == "00:00:02.000"
    extract.assert_not_called()

    frequency_service.process_words(settings)

    extract.assert_called_once_with(
        sentence["start_time"], sentence["end_time"], sentence["audio"]
    )
    with open(source.get_output_file(), encoding="utf-8") as output:
        assert json.load(output)["猫"] == {
            "frequency": 1,
            "definition": False,
            "sentences": [sentence],
        }


def test_video_downloader_logs_extraction_and_failure(tmp_path, caplog, monkeypatch):
    offset = tmp_path / "source.offset"
    offset.write_text("00:00:00.000", encoding="utf-8")
    stream = Mock()
    monkeypatch.setattr(ffmpeg, "input", Mock(return_value=Mock(audio=stream)))
    downloader = VideoDownloader(str(tmp_path / "source.mp4"), str(offset))
    output = str(tmp_path / "clip")

    with caplog.at_level(logging.DEBUG, logger=logger.name):
        assert downloader.extract("1", "2", output) == f"{output}.mp3"
        stream.filter.side_effect = ffmpeg.Error("ffmpeg", b"", b"invalid input")
        assert downloader.extract("1", "2", output) is None

    assert any(
        level == logging.DEBUG and "Start: 1 End: 2" in message
        for _, level, message in caplog.record_tuples
    )
    assert any(
        level == logging.DEBUG and f"saved as {output}.mp3" in message
        for _, level, message in caplog.record_tuples
    )
    assert any(
        level == logging.ERROR and "invalid input" in message
        for _, level, message in caplog.record_tuples
    )


def test_word_check_keeps_prompt_shape_and_filters_known_word(monkeypatch):
    entry = WordEntry(
        "猫", ShortDef("cat", "猫", "ねこ", "neko"), [JapaneseContent("猫。")]
    )
    update = Mock()
    event = Mock()
    socket = Mock()
    monkeypatch.setattr(word_service, "_update_ignore_list", update)
    monkeypatch.setattr(word_service, "Event", lambda: event)
    monkeypatch.setattr(word_service, "socketio", socket)
    event.wait.side_effect = lambda: socket.on_event.call_args.args[1](
        {"word": "猫", "answer": True}
    )

    assert word_service.ask_user({"猫": entry}) == {}
    socket.emit.assert_called_once_with(
        "word_check",
        {
            "word": "猫",
            "frequency": 1,
            "definition": {
                "definition": "cat",
                "kanji": "猫",
                "hiragana": "ねこ",
                "romaji": "neko",
            },
        },
    )
    update.assert_called_once_with(["猫"])
