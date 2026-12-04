# Plan: Verify and tighten OpenRouter setup

- **Status:** proposed
- **Created:** 2026-12-04
- **Upstream:** [OpenRouter API reference](https://openrouter.ai/docs/api-reference/overview)

## Problem and scope

OpenRouter already has a registered provider, accepts an API key and model
through environment variables, and calls `/chat/completions`. Do not
reimplement it. Its configuration validation isn't called by the provider
factory, the sample YAML base URL omits `/v1` even though the implicit
default includes it, and the generic `/models` status probe only establishes
catalog reachability, not that the selected model/key can generate a reply.
This docs handoff does not certify a live hosted request.

## Implementation (small)

1. In `server/app/module/config/llm_config.py`,
   `server/app/module/llm_module.py`, and
   `server/app/resources/config.yaml`, make the URL examples consistent and
   identify missing credentials or model configuration without taking the
   core app offline. Add `OPENROUTER_MODEL` to `.env.example`.
2. In `server/app/gateway/llm/openrouter_provider.py` and, if needed,
   `server/app/controller/llm_controller.py`, distinguish configuration,
   authentication, unavailable model, and upstream failures. Avoid logging
   keys or raw provider error bodies. Make it clear what status does and
   does not prove; do not incur an inference charge on a status request.
3. Add provider/config unit tests and an HTTP-mocked route test under
   `server/tests/`. Update the setup instructions and current specs as
   needed when behavior ships.

## Acceptance

- Mocked tests cover the authorization header, model, endpoint, successful
  response, and missing/invalid configuration, with no credentials required.
- With an approved key and model, a maintainer gets one Chat reply locally
  and one from Compose with no Apple Silicon or sidecar required.
- An absent or invalid key leaves core mining usable, and tests confirm
  failures produce actionable diagnostics without exposing secrets.
