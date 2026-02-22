from __future__ import annotations

from rich.console import Console
from rich.panel import Panel

from voice_agent_lab.orchestration.pipeline import run_once
from voice_agent_lab.settings import load_settings


def main() -> None:
    console = Console()
    settings = load_settings()

    console.print(
        Panel.fit(
            "voice-agent-lab\nLocal Voice MVP",
            title="Voice Agent Lab",
            border_style="cyan",
        )
    )

    env_loaded = "yes" if settings.paths.env_file_exists else "no"
    console.print(f"[bold]Config loaded:[/bold] {settings.paths.config_file}")
    console.print(f"[bold].env present:[/bold] {env_loaded}")
    console.print(f"[bold]STT model:[/bold] {settings.stt.model_path}")
    console.print(f"[bold]LLM model:[/bold] {settings.llm.model}")
    console.print(f"[bold]TTS default voice:[/bold] {settings.tts.default_voice}")

    try:
        result = run_once(settings=settings, console=console)
    except Exception as exc:
        console.print(f"[bold red]Pipeline failed:[/bold red] {exc}")
        raise SystemExit(1) from exc

    console.print(f"[bold]Transcript saved:[/bold] {result.transcript_path}")
    console.print(f"[bold]Detected language:[/bold] {result.detected_language}")
    console.print(f"[bold]User audio:[/bold] {result.user_audio_path}")
    console.print(f"[bold]Reply audio:[/bold] {result.reply_audio_path}")
    console.print(f"[bold]TTS model used:[/bold] {result.tts_model_path}")


if __name__ == "__main__":
    main()
