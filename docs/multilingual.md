# Multilingual Decision Flow

Per-turn automatic language routing.

```mermaid
flowchart TD
    A["Audio Input"] --> B["STT (whisper.cpp)"]
    B --> C["Detect Language"]

    C --> P["Prompt Rule:\nRespond in same language"]
    P --> LLM["Ollama Response"]

    C -->|"es"| VES["Voice: es_ES-sharvard-medium"]
    C -->|"en"| VEN["Voice: en_US-lessac-medium"]
    C -->|"other"| VDEF["Fallback: en_US-lessac-medium"]

    LLM --> SYN["Piper Synthesis"]
    VES --> SYN
    VEN --> SYN
    VDEF --> SYN

    SYN --> OUT["Playback + Transcript"]
```
