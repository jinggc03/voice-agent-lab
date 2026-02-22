# Runtime Interaction Diagram

This pipeline is a multi-runtime system, not a single model call.

```mermaid
flowchart LR
    subgraph PY["Python Orchestrator Process"]
        APP["voice_agent_lab.app"]
        PIPE["orchestration.pipeline"]
        APP --> PIPE
    end

    subgraph EXT["External Runtime Boundaries"]
        FFMPEG["ffmpeg\n(record audio)"]
        WHISPER["whisper-cli\n(STT)"]
        OLLAMA["Ollama API\n(HTTP /api/generate)"]
        PIPER["piper\n(TTS)"]
        AFPLAY["afplay\n(playback)"]
    end

    PIPE -->|"subprocess"| FFMPEG
    PIPE -->|"subprocess"| WHISPER
    PIPE -->|"HTTP"| OLLAMA
    PIPE -->|"subprocess"| PIPER
    PIPE -->|"subprocess"| AFPLAY

    WHISPER -->|"text + detected language"| PIPE
    OLLAMA -->|"assistant text"| PIPE
    PIPER -->|"reply.wav"| PIPE
```
