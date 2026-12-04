# Japanese Tutor

Analyze Japanese subtitles and text, track known words, and optionally use
AnkiConnect, LLM chat, or text-to-speech (TTS).

## Quick start

Run `make` (or `make help`) from the repo root to see all commands. Both
workflows need Git LFS, Make, and a running Docker Engine or Docker Desktop
with Compose 2.24+.

```sh
git clone https://github.com/kjloo/japanese-tutor.git
cd japanese-tutor
git lfs install
git lfs pull                         # pulls the two dictionary archives (~510 MB)
```

### Docker (no local Python or Node needed)

```sh
make docker/run                      # build and start UI, API, and MongoDB
# Open http://localhost:8000
make docker/logs                     # optional: follow service logs
make docker/stop                     # stop, retaining MongoDB data
```

`make docker/build` only builds the bundled UI/API image.
`make infra/up` runs just MongoDB, for local development. The UI is built into
the API image, so it does not need a second container. The Python, Node,
and MongoDB base images support Linux amd64 and arm64; Compose uses the host's
architecture by default (including arm64 on Apple Silicon Docker Desktop).
The first start extracts the UniDic archive into `dictionaries/unidic/` and
can take a little longer.

`make docker/run` runs the app with your UID and GID so shared files stay
writable from the local API. If you run Compose directly, first run
`make data/setup` to create the bind-mount sources as your user, then export
`APP_USER="$(id -u):$(id -g)"` before starting Compose. With rootless Docker, use
`APP_USER=0:0 make docker/run` if your engine maps the host user to container
root. If an older rootful Docker run left root-owned files, restore ownership
of the affected files before switching between Docker and local development.

The app and MongoDB ports bind to loopback by default. For a remote machine,
use a private SSH tunnel or put the app behind an authenticated HTTPS reverse
proxy that forwards WebSockets; do not expose this development stack directly
to the internet. To change the published app port, copy `.env.example` to
`.env` and set `SERVER_PORT` for Docker. To override the development MongoDB
credentials, set both `MONGO_USER` and `MONGO_PASSWORD` **before** creating the
database volume; changing these alone will not update users in an existing
volume.

### Local development (hot reload)

Install **Python 3.13**, **Node.js 24** (includes npm), FFmpeg, and C/C++
build tools for Python packages that build from source. On Ubuntu, for
example, install `build-essential make git-lfs ffmpeg` with apt and use a
Python/Node version manager if the system versions are older. On macOS,
install the Xcode command line tools (`xcode-select --install`) and
`git-lfs ffmpeg python@3.13 node@24` with Homebrew. Make sure `python3.13`
and `node` are on your PATH. You can also pass `PYTHON=/path/to/python3.13`
to `make setup`.

```sh
make setup                           # or make server/setup / make client/setup
make dev                             # API + Vite locally, MongoDB in Docker
# Open http://localhost:5173 (API: http://localhost:8000/docs)
# Ctrl-C stops the web processes; make stop also stops MongoDB.
```

In separate terminals, use `make server/run` for just the API (starts MongoDB)
and `make client/run` for just Vite (uses an API at `http://127.0.0.1:8000`).
Use `make run` for the local stack in the background; logs are in
`.direnv/run/` and `make stop` shuts it down. Stop the Docker app before
starting the local API if both use port 8000.

Add media under `input/<name>/` (for example, `episode.mp4` and `episode.srt`,
or a text file), then restart the API to discover new inputs. An optional
`.offset` file supplies the starting timestamp for audio extraction (for
example, `00:00:02.500`); without it, extraction starts at zero. Generated files
go in `output/` in a fresh checkout. Local setup links the repo-root data
paths from `server/`. If an older checkout has files in `server/input/` and
an empty repo-root `input/`, setup links `input/` to `server/input/` without
moving files, so relative media links still work locally. If both contain
files, review and combine them in `input/` yourself, remove the empty
`server/input/` directory, and rerun setup. Other legacy paths are left alone.
To seed the ignore list from the example, copy `.ignorelist.example` to
`.ignorelist.json` before starting the server.

### Direnv and pre-commit (optional)

Install `direnv` and `pre-commit` using your package manager. Add
`eval "$(direnv hook bash)"` to `~/.bashrc` (or use `zsh` and `~/.zshrc`).
Run `direnv allow` in the repo to load optional `.env` settings and activate the
virtual environment made by `make server/setup`. Entering the directory does
not install packages or modify editor settings. Rerun `make server/setup`
when Python requirements change.

```sh
make hooks/install                   # once after make setup
make quality                         # run hooks against all tracked files
make server/test                     # all server tests; integration needs Docker
make server/test/unit                # or functional / integration (server/tests/README.md)
make client/test
```

The hooks use the installed versions of Ruff, Black, ESLint, and Prettier and
only process matching staged files at commit time. Re-stage any auto-fixes.

### Optional chat, TTS, and Anki

The web stack does not wait for model downloads or sidecars. On Apple Silicon
with macOS 14 or newer, run the MLX sidecars in separate terminals if you need
local inference:

```sh
make sidecar/setup                   # independent environment for MLX
make sidecar/run                     # LLM chat, port 8080
make tts-sidecar/run                 # speech, port 8081
```

For a remote provider, set `LLM_SERVER_URL` / `TTS_SERVER_URL` in `.env` for
local development, or `DOCKER_LLM_SERVER_URL` / `DOCKER_TTS_SERVER_URL` for
Compose. Docker defaults to `host.docker.internal` instead of the container's
loopback; the sidecar must listen on an address Docker can reach. The MLX
targets bind to loopback by default; only change `MLX_HOST` on a trusted
network. For hosted chat, set `LLM_PROVIDER=openrouter` and
`OPENROUTER_API_KEY` in `.env`. For TTS voice cloning, put `train.jsonl`
and its reference WAVs under `my_dataset/`. Compose sends the sidecar the
host path to each WAV, not the path inside the container. If the sidecar
uses a different dataset location, mirror the same relative WAV paths
there and set `DOCKER_TTS_REFERENCE_ROOT` to its absolute dataset path.

Anki is optional; install AnkiConnect in a running Anki instance for deck
integration. The default host is localhost when running locally and
`host.docker.internal` in Compose. Use `ANKI_SERVER_URL` or
`DOCKER_ANKI_SERVER_URL` to override it.

## Server Architecture

The server is a **FastAPI-based Python application** with the following structure:

- **Entry Point**: `server/app/main.py` initializes the FastAPI app and registers routers
- **Routers** (in `server/app/controller/`):
  - `admin_routes` - Administrative endpoints
  - `anki_routes` - Anki deck integration  
  - `debug_routes` - Debugging endpoints
  - `frequency_routes` - Word frequency analysis
  - `io_routes` - Real-time communication (SocketIO)
  - `llm_routes` - LLM chat integration
  - `word_routes` - Word lookup/management
  - `video_routes` - Video processing endpoints

- **Form Processing** (`server/app/form/`):
  - `base_form.py` - Abstract base class for form validation
  - `anki/` - Anki card and settings forms
  - `frequency/` - Frequency analysis forms
  - `llm/` - LLM chat forms

- **Services** (`server/app/service/`): Business logic layer
- **Repositories** (`server/app/repository/`): Data access layer
- **Mappers** (`server/app/mapper/`): Data transformation
- **Models** (`server/app/model/`): Data models
- **Utilities** (`server/app/util/`): Helper functions

- **Key Features**:
  - **SocketIO** for real-time updates
  - **MongoDB** for data persistence
  - **Custom JSON encoder** for specialized serialization
  - **MeCab integration** for Japanese text analysis

---

## Client Architecture

The client is a **React/TypeScript application** built with:

- **Framework**: React with TypeScript
- **Build Tool**: Vite for fast development and production builds
- **Package Management**: npm with `package-lock.json`
- **Linting**: ESLint with React plugins
- **Formatting**: Prettier

- **Key Directories**:
  - `client/src/` - Source code
  - `client/public/` - Static assets
  - `client/node_modules/` - Dependencies (auto-generated)

- **Configuration Files**:
  - `vite.config.ts` - Vite configuration
  - `tsconfig*.json` - TypeScript configurations
  - `eslint.config.js` - ESLint rules

---

## Integration Points

- **Shared Data**: Dictionaries in `dictionaries/`, media in `input/` and `output/`
- **API Communication**: Client ↔ Server via REST API and SocketIO
- **Build System**: Unified `Makefile` orchestrates both stacks
