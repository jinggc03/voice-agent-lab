from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from rich.console import Console

from voice_agent_lab.audio.playback import play_wav
from voice_agent_lab.audio.record_ffmpeg import record_seconds
from voice_agent_lab.llm.ollama import OllamaClient
from voice_agent_lab.settings import Settings
from voice_agent_lab.state import VoiceState
from voice_agent_lab.stt.whispercpp import WhisperCppSTT
from voice_agent_lab.tts.piper import PiperTTS


@dataclass(frozen=True)
class PipelineResult:
    user_audio_path: Path
    user_text: str
    detected_language: str
    assistant_text: str
    reply_audio_path: Path
    transcript_path: Path
    tts_model_path: Path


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
    stt_result = stt.transcribe(user_audio_path)
    state = VoiceState(
        transcript=stt_result.text,
        detected_language=stt_result.detected_language,
    )

    _status(console, f"🌍 Language detected: {state.detected_language}")

    _status(console, "🤖 Thinking...")
    llm = OllamaClient(
        base_url=settings.llm.base_url,
        model=settings.llm.model,
        timeout_seconds=settings.llm.timeout_seconds,
    )
    assistant_text = llm.generate(prompt=_build_language_aware_prompt(state))

    _status(console, "🔊 Speaking...")
    tts_model_path = _resolve_tts_model(settings=settings, language_code=state.detected_language)
    tts = PiperTTS(binary_path=settings.tts.binary_path, model_path=tts_model_path)
    tts.synthesize(text=assistant_text, output_path=reply_audio_path)
    play_wav(reply_audio_path)

    _write_transcript(
        transcript_path,
        detected_language=state.detected_language,
        user_text=state.transcript,
        assistant_text=assistant_text,
        tts_model_path=tts_model_path,
    )

    return PipelineResult(
        user_audio_path=user_audio_path,
        user_text=state.transcript,
        detected_language=state.detected_language,
        assistant_text=assistant_text,
        reply_audio_path=reply_audio_path,
        transcript_path=transcript_path,
        tts_model_path=tts_model_path,
    )


def _build_language_aware_prompt(state: VoiceState) -> str:
    return (
        f"Detected user language code: {state.detected_language}\n"
        "Respond in exactly the same language as the user input. "
        "Do not translate or switch languages.\n\n"
        f"User input:\n{state.transcript}\n\nAssistant:"
    )


def _resolve_tts_model(settings: Settings, language_code: str) -> Path:
    normalized = language_code.strip().lower()
    short_code = normalized.split("-", maxsplit=1)[0]

    voice_file = settings.tts.voices.get(short_code) or settings.tts.default_voice
    candidate = Path(voice_file)
    if not candidate.is_absolute():
        candidate = settings.tts.models_dir / candidate

    if candidate.exists():
        return candidate

    fallback = settings.tts.model_path
    if fallback.exists():
        return fallback

    raise FileNotFoundError(
        f"No TTS model available for language '{language_code}'. "
        f"Checked '{candidate}' and fallback '{fallback}'."
    )


def _write_transcript(
    path: Path,
    detected_language: str,
    user_text: str,
    assistant_text: str,
    tts_model_path: Path,
) -> None:
    timestamp = datetime.now().isoformat(timespec="seconds")
    content = (
        f"timestamp: {timestamp}\n"
        f"language: {detected_language}\n"
        f"tts_model: {tts_model_path}\n"
        f"user: {user_text}\n"
        f"assistant: {assistant_text}\n"
    )
    path.write_text(content, encoding="utf-8")


def _status(console: Console | None, message: str) -> None:
    if console is None:
        print(message)
        return
    console.print(message)
