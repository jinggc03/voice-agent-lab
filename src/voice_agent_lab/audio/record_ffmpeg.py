from __future__ import annotations

from pathlib import Path
import subprocess


def record_seconds(
    output_path: str | Path,
    seconds: int,
    input_device: str = ":0",
    sample_rate: int = 16000,
) -> Path:
    """Record mono WAV audio from the default macOS input using ffmpeg."""
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "avfoundation",
        "-i",
        input_device,
        "-t",
        str(seconds),
        "-ac",
        "1",
        "-ar",
        str(sample_rate),
        "-acodec",
        "pcm_s16le",
        str(output),
    ]

    try:
        subprocess.run(cmd, check=True)
    except FileNotFoundError as exc:
        raise RuntimeError("ffmpeg not found in PATH. Run scripts/setup_macos.sh first.") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"ffmpeg recording failed with code {exc.returncode}.") from exc

    return output
