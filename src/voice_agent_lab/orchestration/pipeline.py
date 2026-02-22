from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from rich.console import Console

from voice_agent_lab.audio.playback import play_wav
from voice_agent_lab.audio.record_ffmpeg import record_seconds
from voice_agent_lab.llm.ollama import OllamaClient
from voice_agent_lab.settings import Settings
from voice_agent_lab.stt.whispercpp import WhisperCppSTT
from voice_agent_lab.tts.piper import PiperTTS


@dataclass(frozen=True)
class PipelineResult:
    user_audio_path: Path
    user_text: str
    assistant_text: str
    reply_audio_path: Path
    transcript_path: Path


def run_once(settings: Settings, console: Console | None = None) -> PipelineResult:
    """Run one local voice roundtrip: record -> stt -> llm -> tts -> playback."""
    settings.data.input_dir.mkdir(parents=True, exist_ok=True)
    settings.data.output_dir.mkdir(parents=True, exist_ok=True)
    settings.data.transcripts_dir.mkdir(parents=True, exist_ok=True)

    user_audio_path = settings.data.input_dir / "user.wav"
    reply_audio_path = settings.data.output_dir / "reply.wav"
    transcript_path = settings.data.transcripts_dir / "latest.txt"

    _status(console, "🎙️ Recording...")
    record_seconds(
        output_path=user_audio_path,
        seconds=settings.audio.seconds,
        input_device=settings.audio.input_device,
        sample_rate=settings.audio.sample_rate,
    )

    _status(console, "🧠 Transcribing...")
    stt = WhisperCppSTT(
        binary_path=settings.stt.binary_path,
        model_path=settings.stt.model_path,
        language=settings.stt.language,
    )
    user_text = stt.transcribe(user_audio_path)

    _status(console, "🤖 Thinking...")
    llm = OllamaClient(
        base_url=settings.llm.base_url,
        model=settings.llm.model,
        timeout_seconds=settings.llm.timeout_seconds,
    )
    assistant_text = llm.generate(prompt=user_text)

    _status(console, "🔊 Speaking...")
    tts = PiperTTS(binary_path=settings.tts.binary_path, model_path=settings.tts.model_path)
    tts.synthesize(text=assistant_text, output_path=reply_audio_path)
    play_wav(reply_audio_path)

    _write_transcript(transcript_path, user_text, assistant_text)

    return PipelineResult(
        user_audio_path=user_audio_path,
        user_text=user_text,
        assistant_text=assistant_text,
        reply_audio_path=reply_audio_path,
        transcript_path=transcript_path,
    )


def _write_transcript(path: Path, user_text: str, assistant_text: str) -> None:
    timestamp = datetime.now().isoformat(timespec="seconds")
    content = (
        f"timestamp: {timestamp}\n"
        f"user: {user_text}\n"
        f"assistant: {assistant_text}\n"
    )
    path.write_text(content, encoding="utf-8")


def _status(console: Console | None, message: str) -> None:
    if console is None:
        print(message)
        return
    console.print(message)
