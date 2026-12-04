---
name: feature-workflow
description: Required workflow for any server/client code change in this repo — write a plan doc, write tests, implement, then validate by running tests/lint/format through Makefile targets only
triggers:
  - user
  - model
allowed-tools:
  - read
  - grep
  - glob
  - edit
  - write
  - exec
---

# Feature Workflow

Invoke this before writing or modifying any code in `server/` or
`client/`. These steps are mandatory, in order.

## 1. Write the plan first

For non-trivial changes, create or update `plans/<slug>.md` before
touching code. Follow the `specs-and-plans` skill for naming, the
`Status:` field, and lifecycle. Trivial fixes (typos, one-line bugs) may
skip the plan file.

## 2. Write tests before the implementation

- **Server (pytest):** tests live under `server/tests/` — controllers in
  `server/tests/controller/`, services/gateways alongside them
  (e.g. `server/tests/service/speech/`), utilities in
  `server/tests/test_tts_utils.py`. Tests mock the MLX/LLM providers, so
  they run anywhere (no Apple Silicon or model download needed).
- **Client (vitest):** tests live alongside source in
  `client/src/**/__tests__/` (e.g. `client/src/api/__tests__/generate.test.ts`).
- For bug fixes, write a test that fails before the fix (red), then make
  it pass (green).

## 3. Implement

- **Server:** FastAPI routes under `server/app/controller/`, domain logic
  in `server/app/service/<domain>/`, external calls in
  `server/app/gateway/<domain>/` (provider pattern), config in
  `server/app/module/config/`. Match existing style — ruff + black
  enforced by pre-commit.
- **Server logging:** No raw `print()`. Use `logger` from
  `app.module.logging_module` at the appropriate level: debug for
  diagnostics, info for significant normal events, warning for unexpected
  recoverable conditions, and error for failed operations.
- **Client:** source under `client/src/` (Vite, TypeScript, CSS
  Modules). Match existing module structure; eslint + prettier enforced
  by pre-commit.

## 4. Validate — always via `make`

Run tests, lint, and format ONLY through Makefile targets. Never call
`pytest`, `vitest`/`npm test`, `ruff`, `black`, `eslint`, `python`, or
`pip` directly:

```bash
make server/test     # pytest
make client/test     # vitest
make server/lint     # ruff --fix
make server/format   # black
make client/lint     # eslint --fix
make client/format   # prettier --write
```

All of these must pass before a change is considered done or committed —
this is the project's commit gate.

All four must pass before a change is considered done or committed —
this is the project's commit gate.

## Environment rules

- Dependencies are installed ONLY by `make server/setup`, which runs pip
  inside the repo's direnv-managed venv (`.direnv/python-3.13`). Never
  run `pip` against the Homebrew/desktop Python; never create throwaway
  venvs.
- In a worktree where `.direnv` is not bootstrapped, put the main
  checkout's venv on `PATH` first, then run `make` normally:

  ```bash
  PATH="/Users/kaleb/Documents/Code/japanese-freq/.direnv/python-3.13/bin:$PATH" make server/test
  ```

- MLX generation requires Apple Silicon — real-audio verification runs on
  the local Mac through the `mlx_audio.server` sidecar
  (`make tts-sidecar/run`, port 8081). `make dev`/`make run`/`make server/run`
  auto-start both sidecars via `infra/up`.
- Workflow constraints: no auto-commit/push; stage changes and present
  the diff for review; commit only on explicit approval.
