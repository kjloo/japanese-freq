import os
from math import isfinite
from urllib.parse import urlsplit


def _is_http_url(value: str) -> bool:
    try:
        url = urlsplit(value)
        return (
            url.scheme in ("http", "https")
            and bool(url.hostname)
            and (url.port is None or url.port > 0)
            and url.username is None
            and not url.query
            and not url.fragment
            and not any(char.isspace() for char in value)
        )
    except (TypeError, ValueError, AttributeError):
        return False


class LLMConfig:
    def __init__(self, config: dict):
        """
        Initialize the LLMConfig class by loading configuration from a YAML file.

        :param config: The configuration dictionary from YAML.
        """
        llm_config = config.get("llm", {})

        self.provider = os.getenv("LLM_PROVIDER", llm_config.get("provider"))

        # MLX-specific configuration
        self.mlx_server_url = os.getenv(
            "LLM_SERVER_URL",
            llm_config.get("mlx_server_url", "http://localhost:8080/v1"),
        )
        self.mlx_model_name = os.getenv(
            "LLM_MODEL_NAME",
            llm_config.get("mlx_model_name", "mlx-community/Qwen3.5-9B-MLX-4bit"),
        )

        self.ollama_server_url = os.getenv(
            "OLLAMA_SERVER_URL",
            llm_config.get("ollama_server_url", "http://localhost:11434/v1"),
        )
        self.ollama_model = os.getenv(
            "OLLAMA_MODEL", llm_config.get("ollama_model", "qwen3:8b")
        )

        # OpenRouter-specific configuration
        self.openrouter_api_key = os.getenv(
            "OPENROUTER_API_KEY", llm_config.get("openrouter_api_key")
        )
        self.openrouter_model = os.getenv(
            "OPENROUTER_MODEL", llm_config.get("openrouter_model", "openai/gpt-4-turbo")
        )
        self.openrouter_base_url = os.getenv(
            "OPENROUTER_BASE_URL",
            llm_config.get("openrouter_base_url", "https://openrouter.ai/api/v1"),
        )

        # Common configuration
        self.temperature = float(llm_config.get("temperature", 0.7))
        self.max_tokens = int(llm_config.get("max_tokens", 2000))
        self.timeout = int(llm_config.get("timeout", 120))

    def validate(self) -> bool:
        """Raise on invalid configuration for the selected provider."""
        if self.provider == "none":
            return True

        match self.provider:
            case "mlx":
                url, url_key = self.mlx_server_url, "LLM_SERVER_URL"
                model, model_key = self.mlx_model_name, "LLM_MODEL_NAME"
            case "ollama":
                url, url_key = self.ollama_server_url, "OLLAMA_SERVER_URL"
                model, model_key = self.ollama_model, "OLLAMA_MODEL"
            case "openrouter":
                url, url_key = self.openrouter_base_url, "OPENROUTER_BASE_URL"
                model, model_key = self.openrouter_model, "OPENROUTER_MODEL"
                if (
                    not isinstance(self.openrouter_api_key, str)
                    or not self.openrouter_api_key.strip()
                ):
                    raise ValueError(
                        "OPENROUTER_API_KEY is required for OpenRouter; set it in .env "
                        "or the environment."
                    )
            case _:
                raise ValueError(
                    "LLM_PROVIDER is required: set it to mlx, ollama, or openrouter "
                    "in .env or the environment (or set llm.provider in YAML). "
                    "Set LLM_PROVIDER=none for word-frequency-only mode."
                )

        if not _is_http_url(url):
            raise ValueError(f"{url_key} must be an absolute HTTP(S) API base URL.")
        if not isinstance(model, str) or not model.strip():
            raise ValueError(f"{model_key} must be a non-empty model name.")
        if not isfinite(self.temperature) or self.temperature < 0:
            raise ValueError("LLM temperature must be a finite, non-negative number.")
        if self.max_tokens <= 0 or self.timeout <= 0:
            raise ValueError("LLM max_tokens and timeout must be positive integers.")
        return True
