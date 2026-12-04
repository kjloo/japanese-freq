# Japanese Freq Agents Guide

## Overview
A hybrid Python/Node.js Japanese word frequency analyzer with integrated
text-to-speech generation:
- **Server**: Python FastAPI backend with MeCab integration, Socket.IO
  progress channel, Anki (AnkiConnect) integration, LLM chat, and TTS.
- **Client**: React/Vite frontend in type-safe TypeScript (mint-green
  theme, CSS Modules).
- **Sidecars** (macOS-local, Apple Silicon MLX — NOT Docker):
  - `mlx_lm.server` on `:8080` — LLM chat (`make sidecar/run`)
  - `mlx_audio.server` on `:8081` — TTS voice clone/design
    (`make tts-sidecar/run`)

## Project Setup

### `make setup`
Installs server (`.direnv` venv) and client (`node_modules`) deps; checks
for `ffmpeg`.

### Manual dependencies
```bash
brew install ffmpeg   # system encoding for TTS output
direnv allow          # runs .envrc: builds the .direnv/ venv (pyenv Python 3.13) and installs requirements.txt
```

## Running the Project

### Full stack
```bash
make dev    # attached, hot reload — starts mongo + both sidecars + uvicorn --reload + vite
make run    # detached — same services, logs to logs/*.log
make stop   # stop everything (ports 8000/5173, sidecars, compose)
```

### Individually
```bash
make server/run   # infra/up (mongo + sidecars) + uvicorn --reload on :8000
make client/run   # vite dev server on :5173 (proxies /api to :8000)
```

### Sidecars only
```bash
make sidecar/run       # mlx_lm server :8080
make tts-sidecar/run   # mlx_audio server :8081 → logs/tts-sidecar.log
make infra/up          # mongo health + wait for both sidecars
```

### Cache cleanup
```bash
make clean    # server + client + docker cleanup
make server/clean   # also kills sidecar processes
```

## Lint / Format
```bash
make server/lint    # ruff --fix
make server/format  # black
make client/lint    # eslint --fix
make client/format  # prettier --write
make format         # both formatters
```

## Server Logging

Do not use raw `print()` statements. Import `logger` from
`app.module.logging_module` and use the appropriate level: `debug` for
diagnostics, `info` for significant normal events, `warning` for unexpected
but recoverable conditions, and `error` for failed operations.

## Documentation Conventions
- **Specs describe current behavior only.** `spec.md` (root) covers the
  project, `server/spec.md` covers the API, `client/spec.md` covers the
  frontend. Update a spec in the same change that alters behavior.
- **Plans describe unimplemented work.** One file per unit of work at
  `plans/<kebab-case-slug>.md` with a `Status:` header
  (`proposed`/`in-progress`/`done`/`abandoned`). When a plan ships, roll
  durable behavior into the spec and delete the plan file. See
  `.agents/skills/specs-and-plans/SKILL.md`.

## Testing
- Run `make server/test` and `make client/test` to verify all unit tests
  pass before committing.
- Server tests live under `server/tests/` (controller/service/gateway
  mirror the `app/` tree).
- Client tests live alongside source in `client/src/**/__tests__/`.
- **Development requires that both server and client tests pass before
  committing.**
- Lint (`make server/lint`, `make client/lint`) and format
  (`make server/format`, `make client/format`) also run as part of the
  test gate.

## Workflow Constraints
- **Do not auto-commit or auto-push changes** unless explicitly
  instructed by the user.
- Stage changes with `git add` and present the diff for review before
  committing.
- Wait for explicit approval before running `git commit` or `git push`.

## Agent Operations (Devin)
- **Skills:** Repo skills under `.agents/skills/` are authoritative for
  how to work here — invoke `feature-workflow` before any server/client
  code change and `specs-and-plans` when writing or updating spec/plan
  docs.
- **Feature workflow (mandatory):** write/update the plan doc → write
  tests first → implement → validate by running tests, lint and format
  through `make` targets only. See
  `.agents/skills/feature-workflow/SKILL.md`.
- **GitHub:** Use the `gh` CLI (already authenticated as the repo owner
  on the local Mac) for creating, editing and commenting on PRs. The
  Devin GitHub integration does not have PR write access to this repo.
- **Where to test:** MLX generation only runs on Apple Silicon. Real-
  audio checks and running the servers must happen on the local Mac
  checkout. Unit tests mock the models, so they run anywhere.
- **Use `make` targets:** Always lean on the project `Makefile` instead
  of invoking `python`, `pip`, `pytest`, `npm`, `uvicorn`, `ruff`, or
  `black` directly. Mappings: installs → `make server/setup` /
  `make client/setup`; tests → `make server/test` / `make client/test`;
  lint/format → `make server/lint` / `make server/format` /
  `make client/lint` / `make client/format`; servers → `make server/run`
  / `make client/run`; full stack → `make dev` / `make run`.
- **Python/pip:** Never run `pip` from the local desktop/Homebrew
  Python — only ever run `pip` inside the repo's direnv-managed
  virtualenv (`.direnv/python-3.13`, created by `.envrc` from the
  pyenv-installed Python). Do not invoke `pip` directly for installs —
  always use `make server/setup`, which runs
  `pip install -r requirements.txt` in the right place (`.envrc` also
  re-syncs automatically when `requirements.txt` changes). With direnv
  active, `make` targets already run inside the venv; in non-interactive
  shells or worktrees where `.direnv` is not bootstrapped, put the main
  checkout's venv on `PATH` first (e.g.
  `PATH="/Users/kaleb/Documents/Code/japanese-freq/.direnv/python-3.13/bin:$PATH" make server/test`)
  or use `direnv exec .`. Do not install packages into the global Python
  or create throwaway venvs.
- **Test environment:** If FastAPI `TestClient` fails with
  `Client.__init__() got an unexpected keyword argument 'app'`, the
  command ran outside the repo venv — re-enter the directory so direnv
  loads (or prefix with `direnv exec .`) and re-run `make server/setup`.
- **Minimize approval prompts:** Batch local-machine commands into as
  few invocations as possible, and clean up temporary files and
  worktrees in the same step.
- **Evidence over guesses:** Verify a fix with a measurement (e.g.
  same-seed before/after comparison) before keeping it. Remove changes
  that do not measurably help, especially ones that add complexity.
- The Workflow Constraints above (no auto-commit/push, stage and show
  the diff, wait for approval) still apply.
