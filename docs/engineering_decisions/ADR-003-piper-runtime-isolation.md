# ADR-003: Piper runtime isolation

## Context
Piper packaging and runtime dependencies can diverge from the main application environment, especially across macOS architectures.

## Decision
Isolate Piper runtime under `tools/piper/.venv` and expose a stable launcher at `tools/piper/piper`.

## Alternatives considered
- Install Piper into the main project environment.
- Use system-wide Piper installation managed outside the repository.

## Consequences
- Pros: dependency conflict reduction, stable runtime boundary, predictable upgrades, lower risk of breaking main app dependencies.
- Cons: additional local environment to bootstrap, larger local footprint, extra setup logic in scripts.

## Status
Accepted
