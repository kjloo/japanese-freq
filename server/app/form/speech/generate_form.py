from typing import override

from app.form.base_form import BaseForm

MODES = ("clone", "generate")


class GenerateForm(BaseForm):
    """
    Form to handle and validate TTS generation requests.
    """

    mode: str = "clone"
    text: str = ""
    lang: str = ""
    filename: str = ""
    name: str = ""
    ref: str = ""
    instruct: str = ""

    def __init__(self, json_data: dict[str]):
        self.name = json_data.get("name")
        self.ref = json_data.get("ref")
        # Backwards compatibility for older clients that sent name/ref only.
        self.mode = json_data.get("mode") or (
            "clone" if self.name and self.ref else "generate"
        )
        self.text = json_data.get("text", "")
        self.lang = json_data.get("lang", "")
        self.filename = json_data.get("filename") or json_data.get("out", "")
        self.instruct = json_data.get("instruct", "")

        self.sampling = {}
        for key in (
            "temperature",
            "top_k",
            "top_p",
            "repetition_penalty",
            "max_tokens",
        ):
            value = json_data.get(key)
            if value is not None and value != "":
                self.sampling[key] = (
                    int(value) if key in ("top_k", "max_tokens") else float(value)
                )
        super().__init__()

    def to_dict(self) -> dict:
        """
        Returns a clean dictionary for the service layer.
        """
        return {
            "mode": self.mode,
            "text": self.text,
            "lang": self.lang,
            "filename": self.filename,
            "name": self.name,
            "ref": self.ref,
            "instruct": self.instruct,
            **self.sampling,
        }

    @override
    def _validate(self):
        if self.mode not in MODES:
            raise ValueError("Invalid mode: expected 'clone' or 'generate'")

        if not self.text or not isinstance(self.text, str):
            raise ValueError("Missing required field: text")

        if not self.lang:
            raise ValueError("Missing required field: lang")

        if self.mode == "clone" and not all([self.name, self.ref]):
            raise ValueError("Clone mode requires: name, ref")

        if self.mode == "generate" and not self.instruct:
            raise ValueError("Generate mode requires: instruct")
