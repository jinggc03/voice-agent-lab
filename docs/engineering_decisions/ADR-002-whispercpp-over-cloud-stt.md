# ADR-002: whisper.cpp over cloud STT

## Context
Speech recognition is a core dependency in the voice pipeline and directly impacts privacy, reproducibility, and operational complexity.

## Decision
Use `whisper.cpp` as the default STT runtime and integrate it through explicit subprocess invocation.

## Alternatives considered
- Cloud STT APIs (managed transcription services).
- Python-native wrappers that abstract runtime execution details.

## Consequences
- Pros: no external API dependency, data remains local, deterministic setup through scripted bootstrap, easier offline demos.
- Cons: binary/model management burden, platform-specific build concerns, manual performance tuning may be needed.

## Status
Accepted
