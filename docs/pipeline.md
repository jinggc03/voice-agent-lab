# Voice Processing Pipeline

Step-by-step flow executed by `make run`.

```mermaid
flowchart TD
    A["1. Recording"] --> B["2. Transcription (whisper.cpp)"]
    B --> C["3. Language Detection"]
    C --> D["4. Prompt Construction"]
    D --> E["5. LLM Generation (Ollama)"]
    E --> F["6. Voice Selection (Piper map)"]
    F --> G["7. Speech Synthesis"]
    G --> H["8. Playback (afplay)"]
    H --> I["Save Transcript + Artifacts"]
```
