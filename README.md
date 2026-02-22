# voice-agent-lab

Repositorio educativo para construir un asistente de voz local:
`Record -> STT -> LLM -> TTS -> Playback`.

## Requisitos

- macOS
- Python 3.12
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Homebrew

## Instalación de uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Developer Quick Start

Flujo recomendado para cualquier desarrollador nuevo:

```bash
git clone <repo>
cd voice-agent-lab
make setup
make run
```

### Setup inicial

```bash
make setup
```

`make setup`:
- instala dependencias macOS
- compila `whisper.cpp`
- descarga modelo STT (`ggml-small.bin`)
- instala binario `piper` compatible con macOS
- descarga voz TTS por defecto (`es_ES-sharvard-medium.onnx`)
- sincroniza entorno Python con `uv sync`

### Ejecutar el asistente

```bash
make run
```

Flujo del MVP:
`record -> transcribe -> llm -> tts -> playback`

### Diagnóstico del entorno

```bash
make doctor
```

`make doctor` reporta estado de:
- `uv`
- `python`
- `ffmpeg`
- `cmake`
- `whisper`
- `ollama`
- `piper`
- `afplay`

### Limpieza de artefactos

```bash
make clean-audio
```

### Nota importante

No usar `python` directamente.
Ejecutar siempre mediante `make` o `uv run`.

## Comandos manuales alternativos

```bash
./scripts/setup_macos.sh
uv sync
uv run python -m voice_agent_lab.app
```

Durante la ejecución verás:

- `🎙️ Recording...`
- `🧠 Transcribing...`
- `🤖 Thinking...`
- `🔊 Speaking...`

## Estructura relevante

- `configs/dev.yaml`: configuración runtime
- `src/voice_agent_lab/audio/`: grabación y playback
- `src/voice_agent_lab/stt/whispercpp.py`: integración STT local
- `src/voice_agent_lab/llm/ollama.py`: cliente Ollama local
- `src/voice_agent_lab/tts/piper.py`: integración TTS local
- `data/input/user.wav`: audio grabado
- `data/output/reply.wav`: audio sintetizado
- `data/transcripts/latest.txt`: transcripción y respuesta

## Nota

Este MVP asume binarios/modelos locales en:

- `tools/whisper.cpp/whisper-cli`
- `tools/whisper.cpp/models/*.bin`
- `tools/piper/piper`
- `tools/piper/models/*.onnx`

## Local STT setup (whisper.cpp)

`setup_macos.sh` ahora automatiza completamente whisper.cpp:

- clona `ggml-org/whisper.cpp` en `tools/whisper.cpp` (si falta)
- compila con CMake
- crea symlink estable `tools/whisper.cpp/whisper-cli`
- descarga modelo default `models/ggml-small.bin`
- ejecuta healthcheck (`whisper-cli --help`)

Comando único:

```bash
./scripts/setup_macos.sh
```

Troubleshooting rápido:

- Si falla con `Missing required command: cmake`, ejecuta `brew install cmake`.
- Si el modelo no descarga, revisa conectividad y reintenta `./scripts/setup_whispercpp.sh`.
- Si cambias el tamaño de modelo, usa `WHISPER_MODEL_SIZE=base ./scripts/setup_whispercpp.sh`.

## Local TTS setup (Piper)

La instalación de Piper está automatizada y forma parte de `make setup` / `./scripts/setup_macos.sh`:

- descarga release oficial de Piper para macOS (wheel por arquitectura)
- guarda binario ejecutable en `tools/piper/piper`
- descarga voz por defecto `es_ES-sharvard-medium.onnx` en `tools/piper/models/`
- ejecuta healthcheck (`tools/piper/piper --help`)

No se requieren pasos manuales para TTS en el flujo estándar.
