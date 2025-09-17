from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Optional

@dataclass
class Segment:
    start: float
    end: float
    text: str

def format_seconds(seconds: Optional[float]) -> Optional[str]:
    if seconds is None:
        return None
    s = int(seconds)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"

def build_frontmatter(
    title: str,
    artist: Optional[str],
    album: Optional[str],
    duration: Optional[float],
    source_file: Path,
    model_name: str,
    language: Optional[str],
) -> str:
    parts = []
    parts.append("---")
    parts.append(f"title: {title}")
    if artist:
        parts.append(f"artist: {artist}")
    if album:
        parts.append(f"album: {album}")
    if duration is not None:
        parts.append(f"duration: {format_seconds(duration)}")
    parts.append(f"source_file: {source_file}")
    parts.append(f"model: {model_name}")
    if language:
        parts.append(f"language: {language}")
    parts.append(f"transcribed_at: {datetime.now().isoformat(timespec='seconds')}")
    parts.append("---")
    return "\n".join(parts) + "\n\n"

def segments_to_lyrics(segments: Iterable[Segment], include_timestamps: bool = True) -> str:
    lines: List[str] = []
    for seg in segments:
        text = (seg.text or "").strip()
        if not text:
            continue
        if include_timestamps:
            start = format_seconds(seg.start) or "00:00"
            end = format_seconds(seg.end) or ""
            lines.append(f"[{start} - {end}]")
        lines.append(text)
        lines.append("")
    return "\n".join(lines).strip() + "\n"

def build_markdown(
    title: str,
    artist: Optional[str],
    album: Optional[str],
    duration: Optional[float],
    source_file: Path,
    model_name: str,
    language: Optional[str],
    segments: Iterable[Segment],
    include_timestamps: bool = True,
) -> str:
    fm = build_frontmatter(
        title=title,
        artist=artist,
        album=album,
        duration=duration,
        source_file=source_file,
        model_name=model_name,
        language=language,
    )
    body = segments_to_lyrics(segments, include_timestamps=include_timestamps)
    return fm + body
