import json

from fastapi.responses import JSONResponse

from app.serde.encoder import CustomJSONEncoder


class CustomJSONResponse(JSONResponse):
    """
    JSON response that serializes objects with a `to_dict` method,
    matching the behavior of the old Flask CustomJSONProvider.
    """

    def render(self, content) -> bytes:
        return json.dumps(content, ensure_ascii=False, cls=CustomJSONEncoder).encode(
            "utf-8"
        )
