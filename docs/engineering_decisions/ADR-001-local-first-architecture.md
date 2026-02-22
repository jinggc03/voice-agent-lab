# ADR-001: Local-first architecture

## Context
The project targets a voice assistant pipeline that is reproducible, privacy-preserving, and suitable for systems engineering experimentation without cloud dependency.

## Decision
Adopt a local-first architecture where STT, LLM, and TTS run on the developer machine by default.

## Alternatives considered
- Cloud-first architecture using managed STT/LLM/TTS APIs.
- Hybrid mode with cloud as default and local as fallback.

## Consequences
- Pros: better privacy, lower roundtrip latency, offline experimentation, cost predictability, stronger reproducibility.
- Cons: local setup complexity, model/runtime compatibility constraints, hardware variability across machines.

## Status
Accepted
