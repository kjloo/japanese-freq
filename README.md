# Japanese Tutor

Mine vocabulary from Japanese text and subtitled media, track words you know,
and turn words into Anki cards. Chat and text-to-speech (TTS) are optional;
you do not need a model, API key, or Apple Silicon for the core app.

## Quickstart

**Requirements for both paths:** Git with Git LFS, Make, and a running
Docker Engine or Docker Desktop with Compose 2.24+. Install Git LFS and run
`git lfs install` once before cloning. The dictionary downloads are about
510 MB.

**Fastest setup — Docker** (UI, API, and MongoDB; no host Python or Node):

```sh
git clone https://github.com/kjloo/japanese-tutor.git
cd japanese-tutor
git lfs pull
make docker/run
```

Open **http://localhost:8000**. Stop with `make docker/stop`; it keeps MongoDB
data.

**Local development on macOS or Linux** (hot-reloading UI and API, MongoDB in
Docker): also install Python **3.13**, Node.js **24** with npm, FFmpeg, and
C/C++ build tools. On Ubuntu, install `build-essential` and `ffmpeg` alongside
the shared requirements and use a version manager for Python and Node if
needed. On macOS, use Xcode Command Line Tools and install `git-lfs`, `ffmpeg`,
`python@3.13`, and `node@24` with Homebrew. Put `python3.13` and `node` on your
PATH; if necessary, pass `PYTHON=/path/to/python3.13` to Make.

```sh
git clone https://github.com/kjloo/japanese-tutor.git
cd japanese-tutor
git lfs pull
make setup
make dev
```

Open **http://localhost:5173** (API docs: http://localhost:8000/docs).
Ctrl-C stops the web processes; `make stop` also stops MongoDB. For a
detached stack, use `make run` and `make stop`; logs are in `.direnv/run/`.
The first API start extracts UniDic and can take longer.

## Run individual pieces

From the repo root, after fetching the dictionaries where required:

| What you need | Commands | Result |
| --- | --- | --- |
| API without the UI | `make server/setup`, then `make server/run` | API on `127.0.0.1:8000`, with MongoDB started by Compose. No Node needed. |
| Vite UI only | `make client/setup`, then `make client/run` | UI on `localhost:5173`; API and WebSocket requests proxy to `127.0.0.1:8000`. An API at that address is still needed for app features. |
| MongoDB only | `make infra/up` | Starts only MongoDB, on `127.0.0.1:27017` by default. No Python, Node, or dictionaries needed. |
| Container image only | `make docker/build` | Builds the bundled UI/API image without starting services. There is no separate client container. |

Use `make help` to discover commands. Stop the Docker app before starting a
local API on the same port. For the Compose stack, use `make docker/logs` to
follow logs and `make docker/stop` to stop it.

Compose builds for the host CPU by default. The Python, Node, and MongoDB
images publish both Linux amd64 and arm64 variants. The local and Compose
quickstarts were smoke-tested on Linux amd64; macOS and a full arm64 app
build still need [end-to-end verification](plans/verify-cross-platform-core-stack.md).
The stack runs without chat, TTS, or Anki; those services are not bundled in
the app image.

### Configuration and data

- Put overrides in a gitignored root `.env` (see [`.env.example`](.env.example)).
  Local Make targets load it into the API; Compose passes it to the app
  container and uses it for Compose settings. Restart the local API or run
  `make docker/run` again after changing it.
- Compose binds its app and MongoDB ports to loopback by default. Set
  `SERVER_PORT` to change the published Docker app port. To change MongoDB
  credentials, set both `MONGO_USER` and `MONGO_PASSWORD` before creating
  its data volume; changing those settings doesn't update an existing user.
  Don't expose this development stack directly to the internet.
- `input/`, `output/`, `dictionaries/`, and `.ignorelist.json` are shared
  between local runs and Compose. If you use Compose directly, run
  `make data/setup` first and export `APP_USER="$(id -u):$(id -g)"` so the
  bind mounts stay writable. With rootless Docker that maps your user to
  container root, use `APP_USER=0:0 make docker/run` if permissions require it.
  If an older Docker run left root-owned files, restore their ownership
  before switching to local development.
- For older local checkouts, setup links an empty root `input/` to a
  populated `server/input/` rather than moving media. If both contain media,
  consolidate it in the root `input/`, remove the now-empty legacy
  directory, and rerun `make server/setup`.

## Use the features

### Vocabulary mining and subtitles

1. Make one directory per source under `input/`. For plain Japanese text,
   use e.g. `input/article/article.txt`. For video, put a media file and its
   subtitles side by side, e.g. `input/episode/episode.mp4` and
   `input/episode/episode.srt` (WebVTT is also accepted). A standalone SRT
   with no matching media in the directory is not discovered.
2. Restart the API so it discovers the new sources. Open **Mine** (`/mine`),
   click **Start**, select the inputs, set the frequency and word filters, and
   click **Process**. Find frequency JSON in `output/<source>/<source>_sub.json`
   and extracted audio for video occurrences alongside it.
3. To watch with restyled subtitles, choose a video source and click
   **Play Video** instead. If extracted audio needs alignment, add a file
   such as `episode.offset` in that source directory, with a timestamp such
   as `00:00:02.500`. The default offset is zero.

### Word Check and known words

Enable **Word Check** before processing to review the candidate words. Mark
words you know to exclude them from the results and add them to the MongoDB
ignore list. To seed the file fallback, initialize `.ignorelist.json` from
[`.ignorelist.example`](.ignorelist.example) before starting the API (the API
prefers a nonempty list in MongoDB). The ignore-list sync and export
operations are also available in the API docs.

### Anki flashcards

Install AnkiConnect in the Anki desktop app and leave Anki running. In
**Mine**, open the gear menu, choose a deck and note model, map the fields,
and save the configuration. In **Start**, select that **Anki Config**, then
**Play Video** and use **Create Anki Card** for a word.

The API defaults to `http://localhost:8765` locally and
`http://host.docker.internal:8765` in Compose. Override with
`ANKI_SERVER_URL` locally or `DOCKER_ANKI_SERVER_URL` for Compose.
AnkiConnect must listen on an address reachable from the API.

### Chat and LLM backends

Configure **one** backend for the API, then open **Chat** (`/chat`) and send
a message. `/api/llm/status` reports the selected provider and availability at
the API origin. If you don't want chat, leave the defaults and don't run an
LLM sidecar. The core app does not wait for it.

#### MLX — supported on Apple Silicon macOS

On an Apple Silicon Mac with macOS 14 or newer, run:

```sh
make sidecar/setup
make sidecar/run
```

Keep the sidecar running. The default API setting is `LLM_PROVIDER=mlx`
and the default model is `mlx-community/Qwen3.5-9B-MLX-4bit`; allow time
for the initial model download. For an alternate compatible MLX server,
set `LLM_SERVER_URL` (local) or `DOCKER_LLM_SERVER_URL` (Compose) to its
`/v1` base URL and set `LLM_MODEL_NAME` to the model it serves.

#### OpenRouter — supported hosted provider

Create an [OpenRouter API key](https://openrouter.ai/keys) and pick a model ID
from [its catalog](https://openrouter.ai/models). Set these in the root
`.env` (replace both placeholders; never commit the key):

```dotenv
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=<your-key>
OPENROUTER_MODEL=<provider/model>
```

Restart the API. These settings work for local and Compose configuration;
no MLX sidecar is needed. Chat requests are sent to OpenRouter and may incur
charges. Explicitly choose an available model rather than relying on the
repository's default model ID.

#### Ollama — planned, not a supported provider yet

Once the [Ollama integration](plans/add-ollama-provider.md) lands, the intended
flow is to install [Ollama](https://ollama.com/), start the app or run
`ollama serve` if it is not already running, and download a model with
`ollama pull <model>`. Then select Ollama in the API configuration, enter
that model's tag, and point the API at Ollama (normally port `11434`, on
the host for local runs or an address reachable from Compose). Restart the
API and open Chat. **Do not set `LLM_PROVIDER=ollama` today**: the current
factory rejects unknown providers.

### Text-to-speech (TTS)

TTS uses the MLX audio sidecar, independently of the chat backend. On Apple
Silicon macOS, run `make sidecar/setup` once, then keep
`make tts-sidecar/run` running on port `8081`. The Qwen3-TTS models can
download on first use. Open **TTS** (`/tts`) and choose a mode:

- **Generate Voice:** Choose a language, describe the voice you want, and
  enter the text. Click **Generate MP3**. No dataset is needed.
- **Voice Clone:** Create `my_dataset/train.jsonl` in the repo root and put
  your reference WAVs under `my_dataset/`. Add one JSON object per line,
  with a speaker `name`, clip `label`, relative `audio` path, and exact
  `text` transcript. For example, put `reference.wav` under
  `my_dataset/speaker/` with this entry:

  ```json
  {"name":"Example speaker","label":"greeting","audio":"speaker/reference.wav","text":"こんにちは。"}
  ```

  Use recordings you have permission to clone. Select the speaker, reference,
  and language, enter new text, then click **Clone Voice**. The dataset
  directory is gitignored and is not supplied by the repo.

Play the result in the TTS tab or find the MP3 in `output/`. If the API
runs in Docker, it reads the mounted dataset but the sidecar must be able to
open the WAV at the **host** path. If the sidecar has its own copy of the
dataset, mirror the relative WAV paths and set `DOCKER_TTS_REFERENCE_ROOT`
to its absolute dataset directory (use `TTS_REFERENCE_ROOT` with a local API).

### Connect to a sidecar from Docker or another machine

For Compose, the default MLX URLs use `host.docker.internal:8080/v1` for
chat and `host.docker.internal:8081/v1` for TTS (both over HTTP). Set
`DOCKER_LLM_SERVER_URL` and/or `DOCKER_TTS_SERVER_URL` in `.env` for a
different reachable host. For a local API, the corresponding settings are
`LLM_SERVER_URL` and `TTS_SERVER_URL`. The MLX Make targets bind to loopback;
if Docker or a separate machine cannot reach the sidecar, set `MLX_HOST`
on the sidecar Make command to a reachable interface on a trusted network.

## Development checks

```sh
make server/test
make client/test
```

The full server suite uses Docker for integration tests; see
[server/tests/README.md](server/tests/README.md) for smaller suites.
Optionally, install `pre-commit` and run `make hooks/install`. Hooks run
Ruff, Black, ESLint, and Prettier on matching staged files; re-stage any
auto-fixes. `make quality` runs those hooks against all tracked files.
If you use direnv, `direnv allow` lets it load `.env` and activate the
Make-managed venv without installing anything on directory entry.

See the [project specification](spec.md) for the architecture and
[AGENTS.md](AGENTS.md) for contributing conventions.

## Planned work

Plans for the Product Engineer (not changes to today's behavior):

- [Add Ollama as a first-class LLM provider](plans/add-ollama-provider.md).
- [Verify and tighten OpenRouter setup and diagnostics](plans/verify-openrouter-setup.md).
- [Verify the core stack across macOS, Linux, and both Docker architectures](plans/verify-cross-platform-core-stack.md).
- Related TTS work: [reduce clipping on short Japanese sentences](plans/fix-last-mora-clipping.md).
