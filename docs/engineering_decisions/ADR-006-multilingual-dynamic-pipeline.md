# ADR-006: Multilingual dynamic pipeline

## Context
A fixed language configuration caused poor recognition and response quality when users switched languages between turns.

## Decision
Detect language per turn during STT, instruct LLM to respond in that language, and select TTS voice dynamically with safe fallback.

## Alternatives considered
- Global language configuration per session.
- Always translate to a single canonical language before generation.

## Consequences
- Pros: natural multilingual interaction, no restart required for language switching, better demo quality and product realism.
- Cons: requires language-aware routing logic, additional voice model assets, occasional mismatch risk on low-confidence detection.

## Status
Accepted
