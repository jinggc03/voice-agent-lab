from __future__ import annotations

from pathlib import Path


def project_root() -> Path:
    # src/voice_agent_lab/utils/paths.py -> repo root is parents[3]
    return Path(__file__).resolve().parents[3]
