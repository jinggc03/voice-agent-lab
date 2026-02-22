from __future__ import annotations

from pathlib import Path
import subprocess


class PiperTTS:
    """Piper CLI wrapper."""

    def __init__(self, binary_path: Path, model_path: Path | None = None) -> None:
        self.binary_path = binary_path
        self.model_path = model_path

    def synthesize(
        self,
        text: str,
        output_path: str | Path,
        model_path: str | Path | None = None,
    ) -> Path:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        selected_model = _resolve_model_path(model_path, self.model_path)

        if not self.binary_path.exists():
            raise FileNotFoundError(
                f"piper binary not found: {self.binary_path}. Expected tools/piper/piper"
            )
        if not selected_model.exists():
            raise FileNotFoundError(f"piper model not found: {selected_model}")

        cmd = [
            str(self.binary_path),
            "--model",
            str(selected_model),
            "--output_file",
            str(output),
        ]

        try:
            subprocess.run(cmd, input=text, text=True, check=True, capture_output=True)
        except subprocess.CalledProcessError as exc:
            details = exc.stderr.strip() or exc.stdout.strip()
            raise RuntimeError(f"piper synthesis failed: {details}") from exc

        return output


def _resolve_model_path(
    requested_model: str | Path | None,
    default_model: Path | None,
) -> Path:
    if requested_model is not None:
        return Path(requested_model)
    if default_model is not None:
        return default_model
    raise ValueError("No Piper model path provided for synthesis.")
