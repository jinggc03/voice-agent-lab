from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VoiceState:
    transcript: str
    detected_language: str
