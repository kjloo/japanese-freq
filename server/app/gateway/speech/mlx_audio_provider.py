import requests

from app.gateway.speech.tts_provider import TTSProvider
from app.module.logging_module import logger


class MLXAudioProvider(TTSProvider):
    """
    TTS provider for the mlx-audio sidecar server.
    Communicates with a local mlx_audio.server instance via HTTP.
    """

    def __init__(self, server_url: str, timeout: int = 300):
        """
        Initialize the MLXAudioProvider.

        :param server_url: Base URL of the mlx-audio server (e.g., "http://localhost:8081/v1").
        :param timeout: Request timeout in seconds.
        """
        self.base_url = server_url
        self.timeout = timeout

    def generate_speech(self, speech_request: dict) -> bytes | None:
        """
        Send a speech request to the mlx-audio server and get MP3 audio back.

        :param speech_request: Fields for the OpenAI-compatible
            /v1/audio/speech endpoint (model, input, lang_code, instruct,
            ref_audio, ref_text, sampling params).
        :return: MP3 audio bytes or None if failed.
        """
        try:
            payload = {
                "response_format": "mp3",
                "stream": False,
                **speech_request,
            }

            response = requests.post(
                f"{self.base_url}/audio/speech",
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()
            return response.content

        except requests.RequestException as e:
            logger.error(f"❌ MLX-Audio Server Error: {type(e).__name__} - {e}")
            return None

    def is_loaded(self) -> bool:
        """
        Check if the mlx-audio server is available.

        :return: True if the server responds on /v1/models, False otherwise.
        """
        try:
            response = requests.get(f"{self.base_url}/models", timeout=5)
            return response.status_code == 200
        except requests.RequestException as e:
            logger.error(f"❌ MLX-Audio Server Health Check Failed: {e}")
            return False

    def get_provider_name(self) -> str:
        """
        Get the name of the provider.

        :return: "mlx-audio".
        """
        return "mlx-audio"
