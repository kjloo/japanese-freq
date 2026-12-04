from app.gateway.speech.mlx_audio_provider import MLXAudioProvider
from app.module.config_module import config
from app.module.logging_module import logger

# TTS configuration and provider
tts_config = config.TTS_CONFIG

tts_provider = MLXAudioProvider(
    server_url=tts_config.server_url,
    timeout=tts_config.timeout,
)
logger.info("✅ TTS Gateway initialized with provider: mlx-audio")
