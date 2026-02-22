from __future__ import annotations

from pathlib import Path
import subprocess


def play_wav(file_path: str | Path) -> None:
    """Play a WAV file on macOS using afplay."""
    audio_path = Path(file_path)
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    cmd = ["afplay", str(audio_path)]

    try:
        subprocess.run(cmd, check=True)
    except FileNotFoundError as exc:
        raise RuntimeError("afplay not found. This pipeline currently supports macOS only.") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"Audio playback failed with code {exc.returncode}.") from exc
