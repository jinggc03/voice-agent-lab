from __future__ import annotations

from pathlib import Path
import re
import subprocess
import tempfile


class WhisperCppSTT:
    """whisper.cpp wrapper using the whisper-cli binary."""

    def __init__(self, binary_path: Path, model_path: Path, language: str = "es") -> None:
        self.binary_path = binary_path
        self.model_path = model_path
        self.language = language

    def transcribe(self, audio_path: str | Path) -> str:
        audio = Path(audio_path)
        if not audio.exists():
            raise FileNotFoundError(f"Input audio not found: {audio}")
        if not self.binary_path.exists():
            raise FileNotFoundError(
                f"whisper.cpp binary not found: {self.binary_path}. "
                "Expected tools/whisper.cpp/whisper-cli"
            )
        if not self.model_path.exists():
            raise FileNotFoundError(f"whisper.cpp model not found: {self.model_path}")

        with tempfile.TemporaryDirectory(prefix="whispercpp_") as tmp_dir:
            output_prefix = Path(tmp_dir) / "transcript"
            cmd = [
                str(self.binary_path),
                "-m",
                str(self.model_path),
                "-f",
                str(audio),
                "-l",
                self.language,
                "-otxt",
                "-of",
                str(output_prefix),
            ]

            try:
                completed = subprocess.run(cmd, check=True, text=True, capture_output=True)
            except subprocess.CalledProcessError as exc:
                details = exc.stderr.strip() or exc.stdout.strip()
                raise RuntimeError(f"whisper.cpp transcription failed: {details}") from exc

            txt_file = Path(f"{output_prefix}.txt")
            if txt_file.exists():
                text = txt_file.read_text(encoding="utf-8").strip()
            else:
                text = _extract_text_from_stdout(completed.stdout)

        if not text:
            raise RuntimeError("whisper.cpp returned an empty transcript.")

        return text


def _extract_text_from_stdout(stdout: str) -> str:
    """Fallback parser for timestamped whisper.cpp stdout lines."""
    lines: list[str] = []
    for raw_line in stdout.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("[") and "]" in line:
            match = re.match(r"^\[[^\]]+\]\s*(.*)$", line)
            if match and match.group(1):
                lines.append(match.group(1).strip())
            continue
    return " ".join(lines).strip()
