import os


class TTSConfig:
    def __init__(self, config: dict):
        """
        Initialize the TTSConfig class by loading configuration from a YAML file.

        :param config: The configuration dictionary from YAML.
        """
        tts_config = config.get("tts", {})

        self.server_url = os.getenv(
            "TTS_SERVER_URL",
            tts_config.get("server_url", "http://localhost:8081/v1"),
        )
        self.reference_root = os.getenv("TTS_REFERENCE_ROOT")
        self.clone_model = os.getenv(
            "TTS_CLONE_MODEL",
            tts_config.get(
                "clone_model", "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit"
            ),
        )
        self.design_model = os.getenv(
            "TTS_DESIGN_MODEL",
            tts_config.get(
                "design_model", "mlx-community/Qwen3-TTS-12Hz-1.7B-VoiceDesign-bf16"
            ),
        )
        self.timeout = int(tts_config.get("timeout", 300))
