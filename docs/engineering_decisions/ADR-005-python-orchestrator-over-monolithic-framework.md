# ADR-005: Python orchestrator over monolithic framework

## Context
The project coordinates heterogeneous runtimes (ffmpeg, whisper.cpp, Ollama, Piper, afplay) with explicit boundaries.

## Decision
Keep orchestration explicit in Python modules instead of adopting a heavy agentic/monolithic framework.

## Alternatives considered
- Full adoption of a high-level agent framework for orchestration.
- Single-runtime abstraction that hides subprocess/runtime boundaries.

## Consequences
- Pros: transparent control flow, clear failure surfaces, easier runtime debugging, explicit systems engineering model.
- Cons: more glue code to maintain, fewer built-in abstractions for advanced agent features.

## Status
Accepted
