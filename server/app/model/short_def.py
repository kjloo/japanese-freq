class ShortDef:
    def __init__(self, definition: str, kanji: str, hiragana: str, romaji: str):
        self.definition = definition
        self.kanji = kanji
        self.hiragana = hiragana
        self.romaji = romaji

    def to_dict(self):
        return {
            "definition": self.definition,
            "kanji": self.kanji,
            "hiragana": self.hiragana,
            "romaji": self.romaji,
        }
