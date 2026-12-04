from unittest.mock import patch

from app.gateway.speech import tts_gateway


@patch("app.gateway.speech.tts_gateway.tts_provider")
def test_generate_speech_success(mock_provider):
    mock_provider.generate_speech.return_value = b"mp3-bytes"
    request = {"model": "m", "input": "Hello"}

    result = tts_gateway.generate_speech(request)

    assert result == b"mp3-bytes"
    mock_provider.generate_speech.assert_called_once_with(request)


@patch("app.gateway.speech.tts_gateway.tts_provider")
def test_generate_speech_failure(mock_provider):
    mock_provider.generate_speech.return_value = None

    result = tts_gateway.generate_speech({"model": "m", "input": "x"})

    assert result is None
    mock_provider.generate_speech.assert_called_once()


@patch("app.gateway.speech.tts_gateway.tts_provider")
def test_is_available(mock_provider):
    mock_provider.is_loaded.return_value = True
    assert tts_gateway.is_available() is True

    mock_provider.is_loaded.return_value = False
    assert tts_gateway.is_available() is False


@patch("app.gateway.speech.tts_gateway.tts_config")
@patch("app.gateway.speech.tts_gateway.tts_provider")
def test_get_provider_info(mock_provider, mock_config):
    mock_provider.get_provider_name.return_value = "mlx-audio"
    mock_provider.is_loaded.return_value = True

    mock_config.clone_model = "clone-model"
    mock_config.design_model = "design-model"
    mock_config.timeout = 300

    info = tts_gateway.get_provider_info()

    assert info["provider"] == "mlx-audio"
    assert info["available"] is True
    assert info["config"]["clone_model"] == "clone-model"
    assert info["config"]["timeout"] == 300
