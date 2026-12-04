from typing import TypedDict

from app.model.frequency.word_entry import WordEntry


class SubtitleResponse(TypedDict):
    content: dict[str, WordEntry]
    subtitles: list[str]
