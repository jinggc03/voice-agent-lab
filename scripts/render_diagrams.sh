#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IN_DIR="$ROOT_DIR/docs/diagrams"
OUT_DIR="$ROOT_DIR/img/diagrams"

mkdir -p "$OUT_DIR"

render_one() {
  local input="$1"
  local output_svg="$2"
  local output_png="$3"

  npx -y @mermaid-js/mermaid-cli -i "$input" -o "$output_svg" -t neutral
  npx -y @mermaid-js/mermaid-cli -i "$input" -o "$output_png" -t neutral -w 1600 -H 900
}

render_one "$IN_DIR/architecture.mmd" "$OUT_DIR/architecture.svg" "$OUT_DIR/architecture.png"
render_one "$IN_DIR/pipeline.mmd" "$OUT_DIR/pipeline.svg" "$OUT_DIR/pipeline.png"
render_one "$IN_DIR/multilingual.mmd" "$OUT_DIR/multilingual.svg" "$OUT_DIR/multilingual.png"
render_one "$IN_DIR/runtime-flow.mmd" "$OUT_DIR/runtime-flow.svg" "$OUT_DIR/runtime-flow.png"

echo "Diagrams rendered in $OUT_DIR"
