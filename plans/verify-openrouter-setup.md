# Plan: Verify live OpenRouter inference

- **Status:** proposed
- **Created:** 2026-12-04
- **Upstream:** [OpenRouter API reference](https://openrouter.ai/docs/api-reference/overview)

## Scope

[#49](https://github.com/kjloo/japanese-tutor/pull/49) validates OpenRouter
settings at startup and tests the provider with mocks. The `/models` probe
only establishes catalog reachability, not that the selected model and key
can generate a reply. This plan covers live verification only.

## Verification (small)

1. Follow the README with an approved OpenRouter key and available model ID.
   Keep both settings in the gitignored `.env`; never record the key.
2. Launch with `make dev LLM_PROVIDER=openrouter` and send a short,
   non-sensitive prompt in Chat. Stop the local stack, then repeat with
   `make docker/run LLM_PROVIDER=openrouter`. Keep MLX and Ollama stopped.
3. Record the model ID, launch modes, and outcome. If generation fails,
   distinguish the catalog probe from the actual inference result.

## Acceptance

- Get a real Chat reply in both launch modes without Apple Silicon or a
  sidecar. A healthy `/models` probe by itself does not count.
