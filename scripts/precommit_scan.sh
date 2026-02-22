#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "[scan] potential secrets"
rg -n \
  "OPENAI_API_KEY|ANTHROPIC_API_KEY|SECRET|TOKEN|PASSWORD|PRIVATE_KEY" \
  . \
  --glob '!docs/release_checklist.md' \
  --glob '!scripts/precommit_scan.sh' || true

echo "[scan] hardcoded absolute paths"
rg -n \
  "/(Users|home)/|[A-Za-z]:\\\\\\\\" \
  . \
  --glob '!docs/release_checklist.md' \
  --glob '!scripts/precommit_scan.sh' || true

echo "[scan] generated/runtime artifacts currently tracked"
git ls-files | rg -n "^data/input/.*\\.wav$|^data/output/.*\\.wav$|^data/transcripts/.*\\.txt$|^tools/.*/models/.*\\.(bin|onnx|json)$|^tools/.*/(whisper-cli|piper)$" || true

echo "[scan] done"
