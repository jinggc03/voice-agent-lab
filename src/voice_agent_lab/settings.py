from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import os

import yaml
from dotenv import load_dotenv

from voice_agent_lab.utils.paths import project_root


@dataclass(frozen=True)
class PathSettings:
    root: Path
    config_file: Path
    env_file: Path
    env_file_exists: bool


@dataclass(frozen=True)
class DataSettings:
    input_dir: Path
    output_dir: Path
    transcripts_dir: Path


@dataclass(frozen=True)
class AudioSettings:
    seconds: int
    input_device: str
    sample_rate: int


@dataclass(frozen=True)
class STTSettings:
    engine: str
    binary_path: Path
    model_path: Path
    language: str


@dataclass(frozen=True)
class LLMSettings:
    provider: str
    base_url: str
    model: str
    timeout_seconds: int


@dataclass(frozen=True)
class TTSSettings:
    engine: str
    binary_path: Path
    model_path: Path
    models_dir: Path
    default_voice: str
    voices: dict[str, str]


@dataclass(frozen=True)
class AppSettings:
    name: str
    environment: str
    log_level: str


@dataclass(frozen=True)
class Settings:
    app: AppSettings
    audio: AudioSettings
    stt: STTSettings
    llm: LLMSettings
    tts: TTSSettings
    data: DataSettings
    paths: PathSettings


def _read_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Invalid YAML root in {path}")
    return data


def _resolve_path(root: Path, value: str) -> Path:
    candidate = Path(value).expanduser()
    if candidate.is_absolute():
        return candidate
    return root / candidate


def load_settings(config_rel_path: str = "configs/dev.yaml") -> Settings:
    root = project_root()
    config_file = root / config_rel_path
    env_file = root / ".env"

    load_dotenv(env_file, override=False)
    config = _read_yaml(config_file)

    app_cfg = config.get("app", {})
    audio_cfg = config.get("audio", {})
    stt_cfg = config.get("stt", {})
    llm_cfg = config.get("llm", {})
    tts_cfg = config.get("tts", {})
    data_cfg = config.get("data", {})

    app = AppSettings(
        name=str(app_cfg.get("name", "voice-agent-lab")),
        environment=os.getenv("VOICE_AGENT_ENV", str(app_cfg.get("environment", "dev"))),
        log_level=os.getenv("LOG_LEVEL", str(app_cfg.get("log_level", "INFO"))),
    )

    audio = AudioSettings(
        seconds=int(audio_cfg.get("seconds", 6)),
        input_device=str(audio_cfg.get("input_device", ":0")),
        sample_rate=int(audio_cfg.get("sample_rate", 16000)),
    )

    stt = STTSettings(
        engine=str(stt_cfg.get("engine", "whispercpp")),
        binary_path=_resolve_path(
            root,
            os.getenv("WHISPERCPP_BIN", str(stt_cfg.get("binary_path", "tools/whisper.cpp/whisper-cli"))),
        ),
        model_path=_resolve_path(
            root,
            os.getenv(
                "WHISPERCPP_MODEL",
                str(stt_cfg.get("model_path", "tools/whisper.cpp/models/ggml-small.bin")),
            ),
        ),
        language=str(stt_cfg.get("language", "auto")),
    )

    llm = LLMSettings(
        provider=str(llm_cfg.get("provider", "ollama")),
        base_url=os.getenv("OLLAMA_BASE_URL", str(llm_cfg.get("base_url", "http://localhost:11434"))),
        model=os.getenv("OLLAMA_MODEL", str(llm_cfg.get("model", "qwen2.5:7b-instruct"))),
        timeout_seconds=int(llm_cfg.get("timeout_seconds", 45)),
    )

    tts_model_path = _resolve_path(
        root,
        os.getenv(
            "PIPER_MODEL",
            str(tts_cfg.get("model_path", "tools/piper/models/es_ES-sharvard-medium.onnx")),
        ),
    )
    tts_models_dir = _resolve_path(
        root,
        str(tts_cfg.get("models_dir", str(tts_model_path.parent))),
    )
    raw_voices = tts_cfg.get("voices", {})
    voices: dict[str, str] = {}
    if isinstance(raw_voices, dict):
        for key, value in raw_voices.items():
            voices[str(key).strip().lower()] = str(value).strip()

    tts = TTSSettings(
        engine=str(tts_cfg.get("engine", "piper")),
        binary_path=_resolve_path(
            root,
            os.getenv("PIPER_BIN", str(tts_cfg.get("binary_path", "tools/piper/piper"))),
        ),
        model_path=tts_model_path,
        models_dir=tts_models_dir,
        default_voice=str(tts_cfg.get("default_voice", "en_US-lessac-medium.onnx")),
        voices=voices,
    )

    data = DataSettings(
        input_dir=_resolve_path(root, str(data_cfg.get("input_dir", "data/input"))),
        output_dir=_resolve_path(root, str(data_cfg.get("output_dir", "data/output"))),
        transcripts_dir=_resolve_path(root, str(data_cfg.get("transcripts_dir", "data/transcripts"))),
    )

    paths = PathSettings(
        root=root,
        config_file=config_file,
        env_file=env_file,
        env_file_exists=env_file.exists(),
    )

    return Settings(app=app, audio=audio, stt=stt, llm=llm, tts=tts, data=data, paths=paths)
