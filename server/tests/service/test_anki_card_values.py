from unittest.mock import Mock

from app.gateway.anki.anki_card_request import AnkiCardRequest
from app.model.anki.anki_values import AnkiValues
from app.model.dictionary import ShortDef
from app.model.frequency.word_freq import WordEntry
from app.model.japanese_content import JapaneseContent
from app.service.anki import anki_service


def test_word_entry_can_supply_anki_fields(monkeypatch):
    first = JapaneseContent("猫がいる。")
    selected = JapaneseContent("猫が寝る。")
    definition = ShortDef("cat", "猫", "ねこ", "neko")
    entry = WordEntry("猫", definition, [first, selected])

    values = AnkiValues.from_word_entry(entry, selected)

    assert values.to_dict() == {
        "kanji": "猫",
        "definition": "cat",
        "hiragana": "ねこ",
        "romaji": "neko",
        "sentence": "猫が寝る。",
    }
    assert AnkiValues.from_word_entry(WordEntry("猫")).to_dict() == {"kanji": "猫"}
    post = Mock(return_value=123)
    monkeypatch.setattr(anki_service.anki_gateway, "post", post)
    request = AnkiCardRequest(
        1, "Deck", "Basic", {"Front": "kanji", "Example": "sentence"}, values
    )

    assert anki_service.create_card_in_deck(request) == 123
    assert post.call_args_list[0].args[1]["note"]["fields"] == {
        "Front": "猫",
        "Example": "猫が寝る。",
    }


def test_anki_endpoint_preserves_default_note_fields(client, monkeypatch):
    post = Mock(return_value=123)
    monkeypatch.setattr(anki_service.anki_gateway, "post", post)

    response = client.post(
        "/api/anki/decks/1/cards",
        json={
            "deck_name": "Deck",
            "model_name": "Basic",
            "settings": {"Front": "kanji", "Back": "definition", "Audio": "audio"},
        },
    )

    assert response.json() == {"note": 123}
    assert post.call_args_list[0].args[1]["note"]["fields"] == {
        "Front": "飲む",
        "Back": "to drink",
    }
