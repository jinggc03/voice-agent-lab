#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PIPER_DIR="$ROOT_DIR/tools/piper"
PIPER_VENV_DIR="$PIPER_DIR/.venv"
MODELS_DIR="$PIPER_DIR/models"
PRIMARY_VOICE_NAME="${PIPER_VOICE_NAME:-es_ES-sharvard-medium}"
PRIMARY_VOICE_BASE_URL="${PIPER_VOICE_BASE_URL:-https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/sharvard/medium}"
EN_FALLBACK_VOICE_NAME="${PIPER_FALLBACK_VOICE_NAME:-en_US-lessac-medium}"
EN_FALLBACK_VOICE_BASE_URL="${PIPER_FALLBACK_VOICE_BASE_URL:-https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium}"
PIPER_RELEASE_API="${PIPER_RELEASE_API:-https://api.github.com/repos/OHF-Voice/piper1-gpl/releases/latest}"

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing required command: $1"
    exit 1
  fi
}

require_cmd curl
require_cmd python3
require_cmd uname

OS="$(uname -s)"
ARCH="$(uname -m)"

if [ "$OS" != "Darwin" ]; then
  echo "Unsupported OS for this script: $OS (expected Darwin/macOS)"
  exit 1
fi

case "$ARCH" in
  arm64)
    WHEEL_SUFFIX="macosx_11_0_arm64.whl"
    ;;
  x86_64)
    WHEEL_SUFFIX="macosx_10_9_x86_64.whl"
    ;;
  *)
    echo "Unsupported macOS architecture: $ARCH"
    exit 1
    ;;
esac

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

WHEEL_URL="$(
  curl -fsSL "$PIPER_RELEASE_API" | \
    python3 -c 'import json,sys; data=json.load(sys.stdin); suffix=sys.argv[1];
for asset in data.get("assets", []):
    name = asset.get("name", "")
    if name.endswith(suffix):
        print(asset.get("browser_download_url", ""))
        raise SystemExit(0)
raise SystemExit(1)' "$WHEEL_SUFFIX"
)" || {
  echo "Could not resolve Piper wheel URL for suffix: $WHEEL_SUFFIX"
  exit 1
}
WHEEL_FILENAME="$(basename "${WHEEL_URL%%\?*}")"

mkdir -p "$PIPER_DIR" "$MODELS_DIR"

echo "Downloading Piper wheel for $ARCH..."
curl -fL "$WHEEL_URL" -o "$TMP_DIR/$WHEEL_FILENAME"

if [ ! -d "$PIPER_VENV_DIR" ]; then
  echo "Creating Piper virtual environment..."
  python3 -m venv "$PIPER_VENV_DIR"
fi

echo "Installing Piper runtime..."
"$PIPER_VENV_DIR/bin/python" -m pip install --upgrade pip >/dev/null
"$PIPER_VENV_DIR/bin/python" -m pip install --upgrade "$TMP_DIR/$WHEEL_FILENAME" pathvalidate >/dev/null

cat > "$PIPER_DIR/piper" << 'WRAPPER'
#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec "$SCRIPT_DIR/.venv/bin/python" -m piper "$@"
WRAPPER
chmod +x "$PIPER_DIR/piper"

ensure_voice_model() {
  local voice_name="$1"
  local base_url="$2"
  local voice_file="${voice_name}.onnx"
  local voice_json_file="${voice_file}.json"
  local model_url="${base_url}/${voice_file}"
  local model_json_url="${base_url}/${voice_json_file}"

  echo "Ensuring voice model (${voice_file})..."
  if [ ! -f "$MODELS_DIR/$voice_file" ]; then
    curl -fL "$model_url" -o "$MODELS_DIR/$voice_file"
  fi

  if [ ! -f "$MODELS_DIR/$voice_json_file" ]; then
    curl -fL "$model_json_url" -o "$MODELS_DIR/$voice_json_file" || true
  fi
}

ensure_voice_model "$PRIMARY_VOICE_NAME" "$PRIMARY_VOICE_BASE_URL"
ensure_voice_model "$EN_FALLBACK_VOICE_NAME" "$EN_FALLBACK_VOICE_BASE_URL"

"$PIPER_DIR/piper" --help >/dev/null

if [ ! -f "$MODELS_DIR/${PRIMARY_VOICE_NAME}.onnx" ]; then
  echo "Expected primary voice model not found: $MODELS_DIR/${PRIMARY_VOICE_NAME}.onnx"
  exit 1
fi
if [ ! -f "$MODELS_DIR/${EN_FALLBACK_VOICE_NAME}.onnx" ]; then
  echo "Expected fallback voice model not found: $MODELS_DIR/${EN_FALLBACK_VOICE_NAME}.onnx"
  exit 1
fi

echo "✅ piper ready"
echo "binary: $PIPER_DIR/piper"
echo "voices: $MODELS_DIR/${PRIMARY_VOICE_NAME}.onnx, $MODELS_DIR/${EN_FALLBACK_VOICE_NAME}.onnx"
