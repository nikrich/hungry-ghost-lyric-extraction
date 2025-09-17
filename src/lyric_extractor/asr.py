from dataclasses import dataclass
from typing import List, Optional, Tuple

from .markdown import Segment

@dataclass
class TranscriptionOptions:
    model_size: str = "medium"
    compute_type: str = "int8"
    beam_size: int = 5
    temperature: float = 0.0
    language: Optional[str] = None
    vad_filter: bool = False  # For music, default to False to avoid dropping vocals

@dataclass
class TranscriptionResult:
    segments: List[Segment]
    language: Optional[str]
    duration: Optional[float]
    model_name: str

def preset_defaults(preset: str) -> Tuple[str, str]:
    p = (preset or "").lower()
    if p == "fast":
        return ("tiny", "int8")
    if p == "balanced":
        return ("small", "int8_float16")
    if p == "accurate":
        return ("medium", "float16")
    return ("medium", "int8")

def transcribe(audio_path: str, opts: TranscriptionOptions) -> TranscriptionResult:
    from faster_whisper import WhisperModel

    model = WhisperModel(opts.model_size, compute_type=opts.compute_type)
    segments_iter, info = model.transcribe(
        audio_path,
        beam_size=opts.beam_size,
        temperature=opts.temperature,
        language=opts.language,
        vad_filter=opts.vad_filter,
    )
    segments: List[Segment] = []
    for s in segments_iter:
        segments.append(Segment(start=float(s.start), end=float(s.end), text=s.text or ""))

    duration = None
    try:
        duration = getattr(info, "duration", None)
    except Exception:
        duration = None

    lang = None
    try:
        lang = getattr(info, "language", None)
    except Exception:
        lang = opts.language

    model_name = f"faster-whisper-{opts.model_size}-{opts.compute_type}"
    return TranscriptionResult(segments=segments, language=lang, duration=duration, model_name=model_name)
