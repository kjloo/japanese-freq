# Plan: Verify and tighten OpenRouter setup

- **Status:** proposed
- **Created:** 2026-12-04
- **Upstream:** [OpenRouter API reference](https://openrouter.ai/docs/api-reference/overview)

## Problem and scope

OpenRouter already has a registered provider and calls `/chat/completions`.
[#49](https://github.com/kjloo/japanese-tutor/pull/49) adds startup validation,
corrects the sample base URL, adds `OPENROUTER_MODEL` to `.env.example`,
covers configuration and a mocked successful request, and stops logging raw
upstream error bodies. Build on that work. The generic `/models` status probe
only establishes catalog reachability, not that the selected model and key
can generate a reply. A live hosted request has not been verified here.

## Implementation (small)

1. In `server/app/gateway/llm/openai_compatible_provider.py` and, if needed,
   `server/app/controller/llm_controller.py`, distinguish authentication,
   unavailable model, and upstream failures without logging keys or raw
   provider error bodies. Make it clear what status does and does not prove;
   do not incur an inference charge on a status request.
2. Add mocked failure cases to the provider/route coverage under
   `server/tests/`. Update the setup instructions and current specs as
   needed when behavior ships.

## Acceptance

- Mocked tests cover invalid credentials, unavailable models, and upstream
  errors, with no live key required and no secrets in diagnostics.
- With an approved key and model, a maintainer gets one Chat reply locally
  and one from Compose with no Apple Silicon or sidecar required.
- Confirm the selected OpenRouter mode rejects missing configuration at
  startup as designed; `LLM_PROVIDER=none` leaves mining usable without a key.
