from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from mutagen import File

@dataclass
class ID3Tags:
    artist: Optional[str]
    title: Optional[str]
    album: Optional[str]
    duration: Optional[float]

def read_tags(path: Path) -> ID3Tags:
    audio = File(path.as_posix(), easy=True)
    if audio is None:
        return ID3Tags(None, None, None, None)

    def first(key: str) -> Optional[str]:
        tags = getattr(audio, "tags", None)
        if not tags:
            return None
        v = tags.get(key)
        if isinstance(v, list) and v:
            return str(v[0]).strip()
        if v:
            return str(v).strip()
        return None

    artist = first("artist")
    title = first("title")
    album = first("album")

    duration = None
    try:
        info = getattr(audio, "info", None)
        if info and getattr(info, "length", None) is not None:
            duration = float(info.length)
    except Exception:
        duration = None

    return ID3Tags(artist=artist, title=title, album=album, duration=duration)
