# CLAUDE.md

> `AGENTS.md` is the canonical guide — it contains the full make-target
> map, workflow constraints, and the direnv/pip rules. Keep this file a
> high-level summary.

## Project Overview
A hybrid Python/Node.js Japanese word frequency analyzer with integrated
text-to-speech, built with:
- **Server**: Python FastAPI backend with MeCab integration, Socket.IO,
  Anki/LLM/TTS support
- **Client**: React/Vite frontend with type-safe TypeScript
- **Sidecars** (Apple Silicon MLX, local only): `mlx_lm.server` :8080
  (LLM), `mlx_audio.server` :8081 (TTS) — auto-started by `make dev`,
  `make run`, `make server/run`, `make infra/up`

## Core Components
- **Server Stack**:
  - `server/app/main.py` - Central application entry point
  - `server/app/form/` - Form processors including Anki + TTS generation
  - `server/app/mapper/` - Data transformation utilities
  - `server/app/service/` - Business logic services (incl. `service/speech/`)
  - `server/app/gateway/` - External integrations (incl. `gateway/speech/`
    → mlx-audio sidecar)
  - Server logging uses `app.module.logging_module.logger` at the
    appropriate level, never raw `print()`.

- **Client Stack**:
  - React components in `client/src`
  - Vite-powered development server
  - TypeScript type definitions

## Integration Architecture
- Shared dictionary storage in `dictionaries/`
- Media handling via `input/` (SRT/MP4) and `output/` directories
- Unified Makefile for cross-stack commands

## Key Configuration
- `.envrc` - Shell environment management (direnv-managed venv; never run
  pip outside it)
- `.pre-commit-config.yaml` - Automated code quality hooks
- `Makefile` - Centralized build/test/command interface
- `my_dataset/` - Gitignored TTS voice-clone dataset (wavs + train.jsonl)
- `server/output/` - Generated MP3s, served at `/api/output/`
