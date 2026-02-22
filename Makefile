SHELL := /bin/bash
.DEFAULT_GOAL := help

OLLAMA_URL ?= http://localhost:11434
WHISPER_CLI ?= tools/whisper.cpp/whisper-cli
WHISPER_MODEL ?= tools/whisper.cpp/models/ggml-small.bin
PIPER_BIN ?= tools/piper/piper
PIPER_MODEL ?= tools/piper/models/es_ES-sharvard-medium.onnx

.PHONY: help sync setup setup-macos setup-whisper run run-py check diagrams clean-audio doctor

help: ## Show available commands
	@echo "Available targets:"
	@awk 'BEGIN {FS = ":.*## ";} /^[a-zA-Z0-9_.-]+:.*## / {printf "  %-14s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

sync: ## Sync Python environment with uv
	uv sync

setup: ## Full setup (system deps + whisper.cpp + uv sync)
	./scripts/setup_macos.sh
	uv sync

setup-macos: ## Install macOS system dependencies and whisper.cpp
	./scripts/setup_macos.sh

setup-whisper: ## Bootstrap whisper.cpp (clone/build/model/healthcheck)
	./scripts/setup_whispercpp.sh

run: ## Run the local voice MVP through script wrapper
	./scripts/run_dev.sh

run-py: ## Run the app directly via uv
	uv run python -m voice_agent_lab.app

check: ## Basic code validation (compileall)
	uv run python -m compileall src

diagrams: ## Render static diagram images from Mermaid sources
	./scripts/render_diagrams.sh

clean-audio: ## Remove generated WAV/TXT artifacts from data folders
	@find data/input -maxdepth 1 -type f -name '*.wav' -delete 2>/dev/null || true
	@find data/output -maxdepth 1 -type f -name '*.wav' -delete 2>/dev/null || true
	@find data/transcripts -maxdepth 1 -type f -name '*.txt' -delete 2>/dev/null || true
	@echo "Audio artifacts cleaned."

doctor: ## Show local environment diagnostics for voice pipeline
	@echo "Voice Agent Lab doctor"
	@echo "----------------------"
	@if command -v uv >/dev/null 2>&1; then \
		echo "[OK] uv: $$(uv --version)"; \
	else \
		echo "[FAIL] uv not found"; \
	fi
	@if command -v uv >/dev/null 2>&1; then \
		PY_BIN="$$(uv run python -c 'import sys; print(sys.executable)' 2>/dev/null || true)"; \
		if [ -n "$$PY_BIN" ]; then echo "[OK] python executable: $$PY_BIN"; else echo "[FAIL] python executable via uv unavailable"; fi; \
	else \
		echo "[FAIL] python executable via uv unavailable"; \
	fi
	@if command -v ffmpeg >/dev/null 2>&1; then echo "[OK] ffmpeg: $$(ffmpeg -version | head -n 1)"; else echo "[FAIL] ffmpeg not found"; fi
	@if command -v cmake >/dev/null 2>&1; then echo "[OK] cmake: $$(cmake --version | head -n 1)"; else echo "[FAIL] cmake not found"; fi
	@if [ -x "$(WHISPER_CLI)" ]; then echo "[OK] whisper-cli: $(WHISPER_CLI)"; else echo "[FAIL] whisper-cli missing at $(WHISPER_CLI)"; fi
	@if [ -f "$(WHISPER_MODEL)" ]; then echo "[OK] whisper model: $(WHISPER_MODEL)"; else echo "[FAIL] whisper model missing at $(WHISPER_MODEL)"; fi
	@if [ -x "$(PIPER_BIN)" ]; then echo "[OK] piper binary found: $(PIPER_BIN)"; else echo "[FAIL] piper binary missing at $(PIPER_BIN)"; fi
	@if [ -f "$(PIPER_MODEL)" ]; then echo "[OK] piper voice model found: $(PIPER_MODEL)"; else echo "[FAIL] piper voice model missing at $(PIPER_MODEL)"; fi
	@if command -v afplay >/dev/null 2>&1; then echo "[OK] afplay available"; else echo "[FAIL] afplay not found"; fi
	@if command -v curl >/dev/null 2>&1; then \
		if curl -fsS "$(OLLAMA_URL)/api/tags" >/dev/null 2>&1; then \
			echo "[OK] ollama server reachable at $(OLLAMA_URL)"; \
		else \
			echo "[FAIL] ollama server not reachable at $(OLLAMA_URL)"; \
		fi; \
	else \
		echo "[FAIL] curl not found (cannot check ollama server)"; \
	fi
