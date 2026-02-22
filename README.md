# voice-agent-lab

![Status](https://img.shields.io/badge/status-experimental-blue)
![Platform](https://img.shields.io/badge/platform-macOS-lightgrey)
![Local-first](https://img.shields.io/badge/AI-local--first-green)

🌐 **Language**
- 🇺🇸 English (default)
- 🇪🇸 [Versión en español ↓](#version-en-espanol)

Local-first AI systems engineering project for real-time voice interaction.

`voice-agent-lab` showcases how to orchestrate heterogeneous local runtimes (`whisper.cpp`, `Ollama`, `Piper`) into a reproducible production-style pipeline with deterministic setup and observable execution.

## Who is this for?

This project is designed for:
- engineers exploring local-first AI systems
- developers learning agent orchestration
- educators demonstrating end-to-end AI pipelines

## What this project demonstrates

- Local AI orchestration across heterogeneous runtimes
- Reproducible AI environments
- Voice interaction pipelines
- Agent-ready architecture
- Product-oriented engineering approach

## Engineering Highlights

- Deterministic local setup (one-command bootstrap)
- Multi-runtime orchestration (CLI + HTTP boundaries)
- Language-adaptive interaction loop
- Observable execution pipeline

## What you learn from this repo

- How STT, LLM, and TTS systems integrate in practice
- How to orchestrate heterogeneous AI runtimes
- How to design reproducible AI environments

## Demo (real execution)

![Terminal demo run](img/demo-terminal.png)

## Why local-first?

- Privacy by default: audio and inference stay on your machine
- Lower latency: local STT/LLM/TTS avoid cloud roundtrips
- Offline experimentation: iterate without external API dependency
- Cloud optionality: reduce vendor lock-in during early system design

## 🧠 System Overview

AI Systems Engineering Lab to experiment with local runtime orchestration (`STT + LLM + TTS`) and dynamic multilingual interaction.

### 1) High-level architecture

```mermaid
flowchart LR
    subgraph Local["Local Execution (macOS)"]
        U["User Audio"] --> IN["Recording\n(data/input/user.wav)"]
        W["whisper.cpp (STT)"] --> P["Python Orchestrator"]
        P --> O["Ollama (LLM)"]
        O --> P
        P --> T["Piper (TTS)"]
        T --> OUT["Audio Output\n(reply.wav + afplay)"]
        IN --> W
        P --> TR["Transcript Store\n(data/transcripts/latest.txt)"]
    end
```

### 2) Pipeline flow

```mermaid
flowchart TD
    A["Recording"] --> B["Transcription"]
    B --> C["Language Detection"]
    C --> D["Prompt Construction"]
    D --> E["LLM Generation"]
    E --> F["Voice Selection"]
    F --> G["Speech Synthesis"]
    G --> H["Playback"]
```

### 3) Multilingual intelligence

```mermaid
flowchart TD
    A["Audio"] --> B["STT"]
    B --> C{"Detected Language"}
    C -->|es| VES["es_ES-sharvard-medium"]
    C -->|en| VEN["en_US-lessac-medium"]
    C -->|other| VDEF["fallback: en_US-lessac-medium"]
    C --> P["Prompt: respond in same language"]
    P --> L["LLM response"]
    L --> S["Piper synthesis"]
    VES --> S
    VEN --> S
    VDEF --> S
    S --> O["Playback + transcript"]
```

### 4) Runtime orchestration

```mermaid
flowchart LR
    PY["Python orchestrator"] -->|"subprocess"| FFMPEG["ffmpeg"]
    PY -->|"subprocess"| WH["whisper-cli"]
    PY -->|"HTTP"| OL["Ollama API"]
    PY -->|"subprocess"| PI["piper"]
    PY -->|"subprocess"| AF["afplay"]
```

Detailed architecture docs:
- [`docs/architecture.md`](docs/architecture.md)
- [`docs/pipeline.md`](docs/pipeline.md)
- [`docs/multilingual.md`](docs/multilingual.md)
- [`docs/runtime-flow.md`](docs/runtime-flow.md)

Source Mermaid files:
- [`docs/diagrams/architecture.mmd`](docs/diagrams/architecture.mmd)
- [`docs/diagrams/pipeline.mmd`](docs/diagrams/pipeline.mmd)
- [`docs/diagrams/multilingual.mmd`](docs/diagrams/multilingual.mmd)
- [`docs/diagrams/runtime-flow.mmd`](docs/diagrams/runtime-flow.mmd)

## Engineering Decisions

Architecture Decision Records (ADR) for key system-level decisions:

- [`docs/engineering_decisions/`](docs/engineering_decisions/)
- Public release checklist: [`docs/release_checklist.md`](docs/release_checklist.md)

## License

MIT License — see [`LICENSE`](LICENSE) for details.

## Repository Artifact & Media Policy

Versioned in git:
- `img/demo-terminal.png`
- source diagrams in `docs/diagrams/*.mmd`

Not versioned in git:
- runtime audio outputs: `data/input/*.wav`, `data/output/*.wav`
- runtime transcripts: `data/transcripts/*.txt`
- downloaded/built models and binaries: `tools/**/models/*.bin`, `tools/**/models/*.onnx`, `tools/**/whisper-cli`, `tools/**/piper`
- local runtime environments/builds: `tools/**/build/`, `tools/piper/.venv/`, `tools/whisper.cpp/`

`make setup` is the reproducible bootstrap path and will re-download/rebuild required local runtimes and models.

## Requirements

- macOS
- Python 3.12
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Homebrew

## Install uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Developer Quick Start

```bash
git clone <repo>
cd voice-agent-lab
make setup
make run
```

### Initial setup

```bash
make setup
```

`make setup`:
- installs macOS dependencies
- builds `whisper.cpp`
- downloads STT model (`ggml-small.bin`)
- installs `piper` runtime for macOS
- downloads default TTS voices (`es_ES-sharvard-medium.onnx` and `en_US-lessac-medium.onnx`)
- syncs Python environment with `uv sync`

### Run assistant

```bash
make run
```

MVP flow:
`record -> transcribe -> llm -> tts -> playback`

### Automatic multilingual support

The pipeline detects language per turn and responds in the same language:

- English input -> English response
- Spanish input -> Spanish response
- language switching between turns -> automatic adaptation without restart

Demo log includes:
- `🌍 Language detected: <code>`

Dynamic Piper voice routing (configured in `configs/dev.yaml`):
- `es -> es_ES-sharvard-medium.onnx`
- `en -> en_US-lessac-medium.onnx`
- safe fallback: default English voice

The LLM receives a per-turn dynamic instruction to answer in the detected user language.

### Environment diagnostics

```bash
make doctor
```

`make doctor` checks:
- `uv`
- `python`
- `ffmpeg`
- `cmake`
- `whisper`
- `ollama`
- `piper`
- `afplay`

### Cleanup artifacts

```bash
make clean-audio
```

### Important note

Do not run raw `python` directly.
Use `make` targets or `uv run`.

## Manual command alternatives

```bash
./scripts/setup_macos.sh
uv sync
uv run python -m voice_agent_lab.app
```

Runtime output states:
- `🎙️ Recording...`
- `🧠 Transcribing...`
- `🤖 Thinking...`
- `🔊 Speaking...`

## Key project structure

- `configs/dev.yaml`: runtime configuration
- `src/voice_agent_lab/audio/`: recording and playback
- `src/voice_agent_lab/stt/whispercpp.py`: local STT integration
- `src/voice_agent_lab/llm/ollama.py`: local Ollama client
- `src/voice_agent_lab/tts/piper.py`: local TTS integration
- `data/input/user.wav`: recorded audio
- `data/output/reply.wav`: synthesized reply
- `data/transcripts/latest.txt`: transcript + assistant response

## Local runtime assumptions

This MVP expects local binaries/models at runtime:
- `tools/whisper.cpp/whisper-cli`
- `tools/whisper.cpp/models/*.bin`
- `tools/piper/piper`
- `tools/piper/models/*.onnx`

## Local STT setup (whisper.cpp)

`setup_macos.sh` automates whisper.cpp setup:

- clones `ggml-org/whisper.cpp` into `tools/whisper.cpp` (if missing)
- builds with CMake
- creates stable symlink `tools/whisper.cpp/whisper-cli`
- downloads default model `models/ggml-small.bin`
- runs healthcheck (`whisper-cli --help`)

Single command:

```bash
./scripts/setup_macos.sh
```

Quick troubleshooting:
- If `cmake` is missing, run `brew install cmake`.
- If model download fails, check connectivity and rerun `./scripts/setup_whispercpp.sh`.
- To change model size: `WHISPER_MODEL_SIZE=base ./scripts/setup_whispercpp.sh`.

## Local TTS setup (Piper)

Piper setup is automated as part of `make setup` / `./scripts/setup_macos.sh`:

- downloads official Piper release for macOS (arch-specific wheel)
- installs runtime launcher at `tools/piper/piper`
- downloads default voices in `tools/piper/models/`
- runs healthcheck (`tools/piper/piper --help`)

No manual TTS steps are required for the standard workflow.

---

<a id="version-en-espanol"></a>
## 🇪🇸 Versión en español

`voice-agent-lab` es un laboratorio de ingeniería de sistemas de IA orientado a ejecución local.

Resumen:
- Orquesta runtimes heterogéneos (`whisper.cpp`, `Ollama`, `Piper`) con un pipeline reproducible.
- Prioriza privacidad, baja latencia y experimentación offline.
- Soporta interacción multilingüe automática (detección de idioma por turno + selección dinámica de voz TTS).

Inicio rápido:
- Ejecuta `make setup` para instalar dependencias y bootstrapping local.
- Ejecuta `make run` para iniciar el pipeline de voz.
- Ejecuta `make doctor` para validar el entorno.

Para instalación, uso y arquitectura completa, ver las secciones en inglés arriba, especialmente:
- **Developer Quick Start**
- **System Overview**
- **Repository Artifact & Media Policy**

### Política de idioma de documentación

- English is the source of truth.
- Spanish section provides a localized overview.
