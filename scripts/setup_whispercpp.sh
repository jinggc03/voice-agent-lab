#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WHISPER_DIR="$ROOT_DIR/tools/whisper.cpp"
WHISPER_REPO="https://github.com/ggml-org/whisper.cpp.git"
MODEL_SIZE="${WHISPER_MODEL_SIZE:-small}"
MODEL_FILE="$WHISPER_DIR/models/ggml-${MODEL_SIZE}.bin"

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing required command: $1"
    exit 1
  fi
}

require_cmd git
require_cmd cmake
require_cmd bash

if [ -d "$WHISPER_DIR/.git" ]; then
  echo "whisper.cpp source already present at tools/whisper.cpp"
elif [ -d "$WHISPER_DIR" ]; then
  if [ -f "$WHISPER_DIR/CMakeLists.txt" ]; then
    echo "whisper.cpp source snapshot detected at tools/whisper.cpp"
  else
    BACKUP_DIR="${WHISPER_DIR}.backup.$(date +%Y%m%d%H%M%S)"
    echo "Placeholder directory found. Moving to $BACKUP_DIR"
    mv "$WHISPER_DIR" "$BACKUP_DIR"
    git clone "$WHISPER_REPO" "$WHISPER_DIR"
  fi
else
  git clone "$WHISPER_REPO" "$WHISPER_DIR"
fi

mkdir -p "$WHISPER_DIR/build"
cmake -S "$WHISPER_DIR" -B "$WHISPER_DIR/build"

CPU_COUNT="$(sysctl -n hw.ncpu 2>/dev/null || echo 4)"
cmake --build "$WHISPER_DIR/build" -j "$CPU_COUNT"

ln -sf "$WHISPER_DIR/build/bin/whisper-cli" "$WHISPER_DIR/whisper-cli"

if [ ! -x "$WHISPER_DIR/whisper-cli" ]; then
  echo "whisper-cli binary was not found after build."
  exit 1
fi

mkdir -p "$WHISPER_DIR/models"
if [ ! -f "$MODEL_FILE" ]; then
  (
    cd "$WHISPER_DIR"
    bash models/download-ggml-model.sh "$MODEL_SIZE"
  )
fi

if [ ! -f "$MODEL_FILE" ]; then
  echo "Expected model not found: $MODEL_FILE"
  exit 1
fi

"$WHISPER_DIR/whisper-cli" --help >/dev/null

echo "✅ whisper.cpp ready"
echo "binary: $WHISPER_DIR/whisper-cli"
echo "model:  $MODEL_FILE"
