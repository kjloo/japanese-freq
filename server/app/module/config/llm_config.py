import os
from enum import StrEnum
from math import isfinite
from urllib.parse import urlsplit


class LLMProviderType(StrEnum):
    MLX = "mlx"
    OLLAMA = "ollama"
    OPENROUTER = "openrouter"
    NONE = "none"

    @classmethod
    def parse(cls, value: object) -> "LLMProviderType":
        if value is None:
            return cls.NONE
        if isinstance(value, str):
            try:
                return cls(value.strip().lower())
            except ValueError:
                pass
        allowed = ", ".join(cls)
        raise ValueError(
            f"LLM_PROVIDER must be one of: {allowed}. "
            "Set it in the environment or llm.provider in YAML."
        )


_CONNECTION_DEFAULTS = {
    LLMProviderType.MLX: (
        "LLM_SERVER_URL",
        "http://localhost:8080/v1",
        "LLM_MODEL_NAME",
        "mlx-community/Qwen3.5-9B-MLX-4bit",
    ),
    LLMProviderType.OLLAMA: (
        "OLLAMA_SERVER_URL",
        "http://localhost:11434/v1",
        "OLLAMA_MODEL",
        "qwen3:8b",
    ),
    LLMProviderType.OPENROUTER: (
        "OPENROUTER_BASE_URL",
        "https://openrouter.ai/api/v1",
        "OPENROUTER_MODEL",
        "openai/gpt-4-turbo",
    ),
}

_LEGACY_PROVIDER_KEYS = {
    "mlx_server_url": "mlx.base_url",
    "mlx_model_name": "mlx.model",
    "ollama_server_url": "ollama.base_url",
    "ollama_model": "ollama.model",
    "openrouter_base_url": "openrouter.base_url",
    "openrouter_model": "openrouter.model",
    "openrouter_api_key": "openrouter.api_key",
}


def _is_http_url(value: object) -> bool:
    if not isinstance(value, str):
        return False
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
    except ValueError:
        return False


class LLMConfig:
    def __init__(self, config: dict):
        """
        Initialize the LLMConfig class by loading configuration from a YAML file.

        :param config: The configuration dictionary from YAML.
        """
        llm_config = config.get("llm", {})

        legacy_keys = [
            f"llm.{old} -> llm.{new}"
            for old, new in _LEGACY_PROVIDER_KEYS.items()
            if old in llm_config
        ]
        if legacy_keys:
            raise ValueError(
                "Move legacy LLM provider settings in your YAML config: "
                + ", ".join(legacy_keys)
            )

        self.provider = LLMProviderType.parse(
            os.getenv("LLM_PROVIDER", llm_config.get("provider"))
        )
        self.base_url = None
        self.model = None
        self.api_key = None
        if self.model_features_enabled:
            provider_config = llm_config.get(self.provider, {})
            if not isinstance(provider_config, dict):
                raise ValueError(f"llm.{self.provider} must be a mapping in YAML.")
            url_key, url_default, model_key, model_default = _CONNECTION_DEFAULTS[
                self.provider
            ]
            self.base_url = os.getenv(
                url_key, provider_config.get("base_url", url_default)
            )
            self.model = os.getenv(
                model_key, provider_config.get("model", model_default)
            )
            if self.provider is LLMProviderType.OPENROUTER:
                self.api_key = os.getenv(
                    "OPENROUTER_API_KEY", provider_config.get("api_key")
                )

        # Common configuration
        self.temperature = float(llm_config.get("temperature", 0.7))
        self.max_tokens = int(llm_config.get("max_tokens", 2000))
        self.timeout = int(llm_config.get("timeout", 120))

    @property
    def model_features_enabled(self) -> bool:
        return self.provider is not LLMProviderType.NONE

    def validate(self) -> bool:
        """Raise on invalid configuration for the selected provider."""
        if not self.model_features_enabled:
            return True

        if self.provider is LLMProviderType.OPENROUTER and (
            not isinstance(self.api_key, str) or not self.api_key.strip()
        ):
            raise ValueError(
                "OPENROUTER_API_KEY is required for OpenRouter; set it in .env "
                "or the environment."
            )

        url_key, _, model_key, _ = _CONNECTION_DEFAULTS[self.provider]
        if not _is_http_url(self.base_url):
            raise ValueError(f"{url_key} must be an absolute HTTP(S) API base URL.")
        if not isinstance(self.model, str) or not self.model.strip():
            raise ValueError(f"{model_key} must be a non-empty model name.")
        if not isfinite(self.temperature) or self.temperature < 0:
            raise ValueError("LLM temperature must be a finite, non-negative number.")
        if self.max_tokens <= 0 or self.timeout <= 0:
            raise ValueError("LLM max_tokens and timeout must be positive integers.")
        return True
