from dataclasses import dataclass, field

from app.model.dictionary import ShortDef
from app.model.japanese_content import JapaneseContent


@dataclass
class WordEntry:
    word: str
    definition: ShortDef | None = None
    content: list[JapaneseContent] = field(default_factory=list)

    @property
    def frequency(self) -> int:
        return len(self.content)

    def add_occurrence(self, occurrence: JapaneseContent) -> None:
        self.content.append(occurrence)

    def _summary(self) -> dict:
        return {
            "frequency": self.frequency,
            "definition": self.definition.to_dict() if self.definition else False,
        }

    def to_word_check_dict(self) -> dict:
        return {"word": self.word, **self._summary()}

    def to_dict(self) -> dict:
        return {
            **self._summary(),
            "content": [entry.to_dict() for entry in self.content],
        }

    def to_export_dict(self) -> dict:
        return {
            **self._summary(),
            "sentences": [entry.to_dict() for entry in self.content],
        }
