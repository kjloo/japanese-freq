from app.gateway.llm.llm_provider import LLMProvider
from app.gateway.llm.openai_compatible_provider import OpenAICompatibleProvider
from app.module.config.llm_config import LLMConfig
from app.module.config_module import config
from app.module.logging_module import logger

# LLM configuration and provider
llm_config = config.LLM_CONFIG


def _create_llm_provider(settings: LLMConfig) -> LLMProvider | None:
    api_key = None
    match settings.provider:
        case "none":
            return None
        case "mlx":
            base_url, model = settings.mlx_server_url, settings.mlx_model_name
        case "ollama":
            base_url, model = settings.ollama_server_url, settings.ollama_model
        case "openrouter":
            base_url, model = settings.openrouter_base_url, settings.openrouter_model
            api_key = settings.openrouter_api_key
        case _:
            raise ValueError("Unknown LLM provider")

    return OpenAICompatibleProvider(
        name=settings.provider,
        base_url=base_url,
        model=model,
        temperature=settings.temperature,
        timeout=settings.timeout,
        api_key=api_key,
    )


llm_provider = _create_llm_provider(llm_config)
logger.info("Configured LLM provider: %s", llm_config.provider)
