from app.module.logging_module import logger
from app.module.tts_module import tts_config, tts_provider


def generate_speech(speech_request: dict) -> bytes | None:
    """
    Generate speech audio via the configured TTS provider.

    :param speech_request: The speech request fields for the provider.
    :return: MP3 audio bytes or None if failed.
    """
    logger.debug("TTS Gateway: Generating speech...")
    audio = tts_provider.generate_speech(speech_request)
    if audio:
        logger.debug(f"TTS Gateway: Received {len(audio)} bytes of audio")
    return audio


def is_available() -> bool:
    """
    Check if the TTS provider is available and responding.

    :return: True if the provider is responsive, False otherwise.
    """
    return tts_provider.is_loaded()


def get_provider_info() -> dict:
    """
    Get information about the configured TTS provider.

    :return: Dictionary with provider information.
    """
    return {
        "provider": tts_provider.get_provider_name(),
        "available": is_available(),
        "config": {
            "clone_model": tts_config.clone_model,
            "design_model": tts_config.design_model,
            "timeout": tts_config.timeout,
        },
    }
