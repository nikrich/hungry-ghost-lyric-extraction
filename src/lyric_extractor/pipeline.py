import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from tqdm import tqdm

from .io_utils import build_output_filename, ensure_unique_path, is_up_to_date, write_atomic
from .logging_utils import get_logger
from .markdown import build_markdown
from .asr import TranscriptionOptions, transcribe
from .separation import separate_vocals
from .tags import read_tags

@dataclass
class JobResult:
    source: Path
    output: Optional[Path]
    status: str   # ok | skipped | error
    message: Optional[str] = None

def process_single_file(
    src: Path,
    output_dir: Path,
    model_size: str,
    compute_type: str,
    beam_size: int,
    temperature: float,
    language: Optional[str],
    use_vocal_separation: bool,
    overwrite: bool,
    vad_filter: bool,
) -> JobResult:
    logger = get_logger("pipeline")
    try:
        tags = read_tags(src)
        base_name = src.stem
        title_for_filename = tags.title or base_name
        artist_for_filename = tags.artist or ""
        filename = build_output_filename(artist_for_filename, title_for_filename, base_name)
        out_path = output_dir / filename
        if not overwrite:
            out_path = ensure_unique_path(out_path)
            if is_up_to_date(src, out_path):
                return JobResult(source=src, output=out_path, status="skipped", message="Up-to-date")

        audio_for_asr = src
        tmp_dir_obj = None
        if use_vocal_separation:
            tmp_dir_obj = Path(tempfile.mkdtemp(prefix="vocals_"))
            vocals = separate_vocals(src, tmp_dir_obj, logger=logger)
            if vocals is not None:
                audio_for_asr = vocals

        opts = TranscriptionOptions(
            model_size=model_size,
            compute_type=compute_type,
            beam_size=beam_size,
            temperature=temperature,
            language=language,
            vad_filter=vad_filter,
        )
        result = transcribe(str(audio_for_asr), opts)

        title = tags.title or src.stem
        artist = tags.artist
        album = tags.album
        duration = tags.duration if tags.duration else result.duration

        md = build_markdown(
            title=title,
            artist=artist,
            album=album,
            duration=duration,
            source_file=src,
            model_name=result.model_name,
            language=result.language,
            segments=result.segments,
            include_timestamps=True,
        )
        write_atomic(out_path, md)

        try:
            if tmp_dir_obj and tmp_dir_obj.exists():
                import shutil
                shutil.rmtree(tmp_dir_obj, ignore_errors=True)
        except Exception:
            pass

        return JobResult(source=src, output=out_path, status="ok")
    except Exception as e:
        return JobResult(source=src, output=None, status="error", message=str(e))

def process_files(
    files: List[Path],
    output_dir: Path,
    model_size: str,
    compute_type: str,
    beam_size: int,
    temperature: float,
    language: Optional[str],
    use_vocal_separation: bool,
    overwrite: bool,
    num_workers: int = 1,
    vad_filter: bool = False,
) -> List[JobResult]:
    output_dir.mkdir(parents=True, exist_ok=True)
    results: List[JobResult] = []

    if num_workers <= 1:
        for src in tqdm(files, desc="Transcribing", unit="file"):
            results.append(
                process_single_file(
                    src,
                    output_dir,
                    model_size,
                    compute_type,
                    beam_size,
                    temperature,
                    language,
                    use_vocal_separation,
                    overwrite,
                    vad_filter,
                )
            )
        return results

    with ProcessPoolExecutor(max_workers=num_workers) as ex, tqdm(total=len(files), desc="Transcribing", unit="file") as pbar:
        future_map = {
            ex.submit(
                process_single_file,
                src,
                output_dir,
                model_size,
                compute_type,
                beam_size,
                temperature,
                language,
                use_vocal_separation,
                overwrite,
                vad_filter,
            ): src
            for src in files
        }
        for fut in as_completed(future_map):
            try:
                results.append(fut.result())
            except Exception as e:
                results.append(JobResult(source=future_map[fut], output=None, status="error", message=str(e)))
            finally:
                pbar.update(1)
    return results
