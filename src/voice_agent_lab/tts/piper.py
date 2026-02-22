from __future__ import annotations

from pathlib import Path
import subprocess


class PiperTTS:
    """Piper CLI wrapper."""

    def __init__(self, binary_path: Path, model_path: Path) -> None:
        self.binary_path = binary_path
        self.model_path = model_path

    def synthesize(self, text: str, output_path: str | Path) -> Path:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

        if not self.binary_path.exists():
            raise FileNotFoundError(
                f"piper binary not found: {self.binary_path}. Expected tools/piper/piper"
            )
        if not self.model_path.exists():
            raise FileNotFoundError(f"piper model not found: {self.model_path}")

        cmd = [
            str(self.binary_path),
            "--model",
            str(self.model_path),
            "--output_file",
            str(output),
        ]

        try:
            subprocess.run(cmd, input=text, text=True, check=True, capture_output=True)
        except subprocess.CalledProcessError as exc:
            details = exc.stderr.strip() or exc.stdout.strip()
            raise RuntimeError(f"piper synthesis failed: {details}") from exc

        return output
