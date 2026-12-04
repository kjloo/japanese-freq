import subprocess
import sys

import pytest

from app.module.config.llm_config import LLMConfig


@pytest.mark.parametrize("provider", ["mlx", "ollama", "openrouter", "none"])
def test_validate_accepts_explicit_provider(provider, monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    config = LLMConfig({"llm": {"provider": provider, "openrouter_api_key": "test"}})
    assert config.validate()


@pytest.mark.parametrize(
    ("settings", "invalid_key"),
    [
        ({}, "LLM_PROVIDER"),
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
