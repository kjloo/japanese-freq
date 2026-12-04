from abc import ABC, abstractmethod


class TTSProvider(ABC):
    """
    Abstract base class for TTS providers.
    Defines the interface that all TTS implementations must follow.
    """

    @abstractmethod
    def generate_speech(self, speech_request: dict) -> bytes | None:
        """
        Generate speech audio from a request payload.

        :param speech_request: The OpenAI-compatible speech request fields
            (model, input, lang_code, instruct, ref_audio, ref_text, sampling).
        :return: MP3 audio bytes or None if failed.
        """

    @abstractmethod
    def is_loaded(self) -> bool:
        """
        Check if the TTS provider is available and responding.

        :return: True if the provider is responsive, False otherwise.
        """

    @abstractmethod
    def get_provider_name(self) -> str:
        """
        Get the name of the provider.

        :return: Provider name (e.g., "mlx-audio").
        """
