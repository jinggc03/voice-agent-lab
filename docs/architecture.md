# System Architecture

High-level view of the local AI voice assistant as a composed system of runtimes.

```mermaid
flowchart LR
    subgraph Local["Local Execution (macOS)"]
        U["User Audio"] --> IN["Recording\n(data/input/user.wav)"]

        subgraph STT["STT Runtime"]
            W["whisper.cpp\n(whisper-cli)"]
        end

        subgraph ORCH["Orchestration Runtime"]
            P["Python Pipeline\n(voice_agent_lab)"]
        end

        subgraph LLM["LLM Runtime"]
            O["Ollama\n(local model)"]
        end

        subgraph TTS["TTS Runtime"]
            T["Piper\n(dynamic voice)"]
        end

        IN --> W --> P --> O --> P --> T --> OUT["Audio Output\n(data/output/reply.wav + afplay)"]
        P --> TR["Transcript Store\n(data/transcripts/latest.txt)"]
    end
```
