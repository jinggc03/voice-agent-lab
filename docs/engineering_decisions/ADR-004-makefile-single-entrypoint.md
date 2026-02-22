# ADR-004: Makefile as single developer entrypoint

## Context
Multiple scripts and runtime commands can create inconsistent onboarding and fragmented developer workflows.

## Decision
Use `Makefile` targets (`make setup`, `make run`, `make doctor`, etc.) as the standard operator interface for local development.

## Alternatives considered
- Direct script execution only (`scripts/*.sh`).
- Python task runners or custom CLI wrapper.

## Consequences
- Pros: consistent command surface, simpler onboarding, clearer automation hooks, reduced command drift.
- Cons: adds one abstraction layer, contributors must learn available make targets.

## Status
Accepted
