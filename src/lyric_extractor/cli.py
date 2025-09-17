from pathlib import Path
from typing import Optional

import typer

from .asr import preset_defaults
from .io_utils import ffmpeg_available, find_audio_files
from .logging_utils import setup_logging, get_logger
from .pipeline import process_files

def cli(
    input_dir: Path = typer.Argument(..., exists=True, file_okay=False, dir_okay=True, readable=True, help="Directory with audio files"),
    output_dir: Path = typer.Option(Path("output"), "--output-dir", "-o", help="Directory to write Markdown"),
    model: str = typer.Option("medium", "--model", help="Whisper model size", case_sensitive=False),
    compute_type: str = typer.Option("int8", "--compute-type", help="CTranslate2 compute type", case_sensitive=False),
    language: Optional[str] = typer.Option(None, "--language", "-l", help="Force language code; default is auto-detect"),
    beam_size: int = typer.Option(5, "--beam-size", help="Beam size for decoding"),
    temperature: float = typer.Option(0.0, "--temperature", help="Decoding temperature"),
    speed_vs_accuracy: Optional[str] = typer.Option(None, "--speed-vs-accuracy", "--preset", case_sensitive=False, help="Preset: fast, balanced, accurate"),
    vocal_separation: bool = typer.Option(False, "--vocal-separation", help="Enable demucs vocal separation"),
    num_workers: int = typer.Option(1, "--num-workers", "-j", min=1, help="Parallel workers for per-file processing"),
    recursive: bool = typer.Option(True, "--recursive/--no-recursive", help="Recurse into subdirectories"),
    pattern: str = typer.Option("*.mp3", "--pattern", help="Glob pattern for files"),
    overwrite: bool = typer.Option(False, "--overwrite", help="Overwrite existing outputs"),
    vad: bool = typer.Option(False, "--vad/--no-vad", help="Enable VAD filter (may drop vocals in music). Default is --no-vad for music."),
    verbose: int = typer.Option(1, "--verbose", "-v", count=True, help="Increase verbosity"),
):
    setup_logging(verbosity=verbose)
    logger = get_logger("cli")

    if not ffmpeg_available():
        typer.secho(
            "ffmpeg not found in PATH. Install with: brew install ffmpeg",
            fg=typer.colors.YELLOW,
        )

    files = find_audio_files(input_dir, pattern=pattern, recursive=recursive)
    if not files:
        typer.secho("No matching audio files found.", fg=typer.colors.RED)
        raise typer.Exit(code=1)

    if speed_vs_accuracy:
        m_default, c_default = preset_defaults(speed_vs_accuracy)
        if model == "medium":
            model = m_default
        if compute_type == "int8":
            compute_type = c_default

    typer.secho(
        f"Found {len(files)} files. Model={model}, compute={compute_type}, workers={num_workers}",
        fg=typer.colors.BLUE,
    )

    results = process_files(
        files=files,
        output_dir=output_dir,
        model_size=model,
        compute_type=compute_type,
        beam_size=beam_size,
        temperature=temperature,
        language=language,
        use_vocal_separation=vocal_separation,
        overwrite=overwrite,
        num_workers=num_workers,
        vad_filter=vad,
    )

    ok = sum(1 for r in results if r.status == "ok")
    skipped = sum(1 for r in results if r.status == "skipped")
    errors = [r for r in results if r.status == "error"]

    typer.secho(
        f"Done. ok={ok}, skipped={skipped}, errors={len(errors)}",
        fg=typer.colors.GREEN if not errors else typer.colors.YELLOW,
    )
    for e in errors[:10]:
        typer.secho(f"Error: {e.source} -> {e.message}", fg=typer.colors.RED)

    raise typer.Exit(code=1 if errors else 0)

def main():
    typer.run(cli)

if __name__ == "__main__":
    main()
