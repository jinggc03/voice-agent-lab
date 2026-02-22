#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew no encontrado. Instala Homebrew primero: https://brew.sh"
  exit 1
fi

echo "Installing system dependencies (ffmpeg, portaudio, cmake)..."
brew update
brew install ffmpeg portaudio cmake

"$ROOT_DIR/scripts/setup_whispercpp.sh"
"$ROOT_DIR/scripts/setup_piper.sh"

echo
echo "Setup listo. Siguientes pasos:"
echo "1) Asegura que Ollama esté instalado y corriendo (ollama serve)."
echo "2) Ejecuta: uv sync && uv run python -m voice_agent_lab.app"
