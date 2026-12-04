import os
import re

from app.model.content.source_content import SourceContent
from app.model.japanese_content import JapaneseContent


class TextContent(SourceContent):
    def __init__(self, input_dir: str, output_dir: str, text: str):
        super().__init__(input_dir, output_dir)
        self.text = text

    def parse_file(self) -> list[JapaneseContent]:
        input_file = self._get_text()
        data = []
        with open(input_file) as f:
            data = f.read().strip()
        lines = re.findall(r"[^。？！]+.?", data)
        content: list[JapaneseContent] = []
        for line in lines:
            jc = JapaneseContent(line, None, None)
            content.append(jc)
        return content

    def _get_text(self) -> str:
        return os.path.join(self.input_dir, self.text)
