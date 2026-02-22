from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
import subprocess
import tempfile


@dataclass(frozen=True)
class STTResult:
    text: str
    detected_language: str


class WhisperCppSTT:
    """whisper.cpp wrapper using the whisper-cli binary."""

    def __init__(self, binary_path: Path, model_path: Path, language: str = "auto") -> None:
        self.binary_path = binary_path
        self.model_path = model_path
        self.language = language

    def transcribe(self, audio_path: str | Path) -> STTResult:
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
                "-oj",
                "-otxt",
                "-of",
                str(output_prefix),
            ]
            if self.language and self.language.lower() != "auto":
                cmd.extend(["-l", self.language])

            try:
                completed = subprocess.run(cmd, check=True, text=True, capture_output=True)
            except subprocess.CalledProcessError as exc:
                details = exc.stderr.strip() or exc.stdout.strip()
                raise RuntimeError(f"whisper.cpp transcription failed: {details}") from exc

            txt_file = Path(f"{output_prefix}.txt")
            json_file = Path(f"{output_prefix}.json")
            if txt_file.exists():
                text = txt_file.read_text(encoding="utf-8").strip()
            else:
                text = _extract_text_from_stdout(completed.stdout)
            detected_language = _extract_language(
                json_file=json_file,
                stderr=completed.stderr,
                default="en",
            )

        if not text:
            raise RuntimeError("whisper.cpp returned an empty transcript.")

        return STTResult(text=text, detected_language=detected_language)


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


def _extract_language(json_file: Path, stderr: str, default: str) -> str:
    if json_file.exists():
        try:
            payload = json.loads(json_file.read_text(encoding="utf-8"))
            result = payload.get("result", {})
            if isinstance(result, dict):
                value = result.get("language")
                if isinstance(value, str) and value.strip():
                    return _normalize_language_code(value)
            params = payload.get("params", {})
            if isinstance(params, dict):
                value = params.get("language")
                if isinstance(value, str) and value.strip():
                    return _normalize_language_code(value)
        except json.JSONDecodeError:
            pass

    match = re.search(r"lang\s*=\s*([a-zA-Z_-]+)", stderr)
    if match:
        return _normalize_language_code(match.group(1))

    return _normalize_language_code(default)


def _normalize_language_code(value: str) -> str:
    token = value.strip().lower().replace("_", "-")
    if not token:
        return "en"
    return token.split("-", maxsplit=1)[0]
