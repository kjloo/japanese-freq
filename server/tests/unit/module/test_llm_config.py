import subprocess
import sys

import pytest

from app.module.config.llm_config import LLMConfig, LLMProviderType


@pytest.mark.parametrize("provider", list(LLMProviderType))
def test_validate_accepts_explicit_provider(provider, monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    config = LLMConfig(
        {"llm": {"provider": provider.value, "openrouter": {"api_key": "test"}}}
    )
    assert config.provider is provider
    assert config.validate()


def test_unset_provider_defaults_to_none(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER")
    config = LLMConfig({})
    assert config.provider is LLMProviderType.NONE
    assert config.validate()


def test_legacy_provider_keys_report_replacements_even_when_disabled(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "none")
    legacy_settings = {
        "mlx_server_url": "mlx.base_url",
        "mlx_model_name": "mlx.model",
        "ollama_server_url": "ollama.base_url",
        "ollama_model": "ollama.model",
        "openrouter_base_url": "openrouter.base_url",
        "openrouter_model": "openrouter.model",
        "openrouter_api_key": "openrouter.api_key",
    }

    with pytest.raises(ValueError) as exc:
        LLMConfig({"llm": dict.fromkeys(legacy_settings, "legacy-value")})

    message = str(exc.value)
    for old, new in legacy_settings.items():
        assert f"llm.{old} -> llm.{new}" in message
    assert "legacy-value" not in message


def test_env_selects_only_the_active_provider_block(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", " OLLAMA ")
    monkeypatch.setenv("OLLAMA_MODEL", "model:env")
    monkeypatch.delenv("OLLAMA_SERVER_URL", raising=False)
    config = LLMConfig(
        {
            "llm": {
                "provider": "mlx",
                "mlx": "unused malformed provider settings",
                "ollama": {"base_url": "http://ollama:11434/v1", "model": "model:yaml"},
            }
        }
    )
    assert config.provider is LLMProviderType.OLLAMA
    assert config.base_url == "http://ollama:11434/v1"
    assert config.model == "model:env"
    assert config.validate()


@pytest.mark.parametrize(
    ("settings", "invalid_key"),
    [
        ({"LLM_PROVIDER": ""}, "LLM_PROVIDER"),
        ({"LLM_PROVIDER": "unknown"}, "LLM_PROVIDER"),
        ({"LLM_PROVIDER": "mlx", "LLM_SERVER_URL": "not-a-url"}, "LLM_SERVER_URL"),
        ({"LLM_PROVIDER": "ollama", "OLLAMA_MODEL": " "}, "OLLAMA_MODEL"),
        (
            {"LLM_PROVIDER": "openrouter", "OPENROUTER_API_KEY": ""},
            "OPENROUTER_API_KEY",
        ),
    ],
)
def test_invalid_config_prevents_app_startup(settings, invalid_key, monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    for key, value in settings.items():
        monkeypatch.setenv(key, value)

    result = subprocess.run(
        [sys.executable, "-c", "import app.main"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert f"ValueError: {invalid_key}" in result.stderr
    if invalid_key == "LLM_PROVIDER":
        assert "mlx, ollama, openrouter, none" in result.stderr
