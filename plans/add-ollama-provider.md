# Plan: Add Ollama as an LLM provider

- **Status:** proposed
- **Created:** 2026-12-04
- **Upstream:** [Ollama OpenAI compatibility](https://docs.ollama.com/api/openai-compatibility)

## Problem and scope

The Chat API supports MLX and OpenRouter, but setting `LLM_PROVIDER=ollama`
currently raises an unknown-provider error during API import. Give local
macOS/Linux and Compose users an explicit way to use a host-run Ollama
instance. Ollama and model downloads stay outside the core stack.

## Implementation (medium)

1. In `server/app/module/config/llm_config.py` and
   `server/app/resources/config.yaml`, add provider-specific URL and model
   settings (proposed: `OLLAMA_BASE_URL` and `OLLAMA_MODEL`). Default the
   local URL to `http://127.0.0.1:11434/v1` and document that the model must
   match a pulled tag. Keep the existing MLX/OpenRouter settings intact.
2. Add an adapter under `server/app/gateway/llm/` and register it in
   `server/app/module/llm_module.py`. Prefer Ollama's OpenAI-compatible
   endpoints for generation and model discovery; reuse shared request
   behavior only where the providers actually agree. Report unavailable
   service or model clearly through the current status and generation
   endpoints without blocking core startup.
3. Update `docker-compose.yml` and `.env.example` for an Ollama-specific
   address from the container. Document how to make the host service
   reachable without exposing it publicly. Promote the README's proposed
   instructions to verified ones and record the shipped behavior in the
   specs.

## Acceptance

- Unit tests cover provider selection, the outbound model/messages/options,
  response mapping, and an offline or missing model. Functional tests
  exercise the existing Chat endpoints against a mocked Ollama service.
- On local macOS or Linux, start Ollama, pull a documented tag, and get a
  Chat reply; repeat with the app in Compose and Ollama on its host.
- Stopping Ollama leaves core mining available. The existing MLX and
  OpenRouter configurations still select the original providers.
