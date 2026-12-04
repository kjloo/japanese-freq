from dataclasses import dataclass

from app.model.anki.anki_values import AnkiValues


@dataclass
class AnkiCardRequest:
    deck_id: int
    deck_name: str
    model_name: str
    settings: dict[str, str]
    values: AnkiValues | None = None
