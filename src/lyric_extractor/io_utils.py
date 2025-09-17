import fnmatch
import os
import re
import shutil
from pathlib import Path
from typing import List, Optional

def find_audio_files(input_dir: Path, pattern: str = "*.mp3", recursive: bool = True) -> List[Path]:
    base = Path(input_dir)
    candidates = base.rglob("*") if recursive else base.glob("*")
    pattern_l = pattern.lower()
    files = []
    for p in candidates:
        if not p.is_file():
            continue
        if pattern_l in ("*.mp3", "mp3"):
            if p.suffix.lower() == ".mp3":
                files.append(p)
        else:
            if fnmatch.fnmatch(p.name.lower(), pattern_l):
                files.append(p)
    files.sort()
    return files

def sanitize_filename(name: str, max_length: int = 150) -> str:
    safe = re.sub(r"[\\/:*?\"<>|]", " ", name)
    safe = re.sub(r"\s+", " ", safe)
    safe = safe.strip(" ._-")
    if len(safe) > max_length:
        safe = safe[:max_length].rstrip()
    return safe

def build_output_filename(artist: str, title: str, fallback_basename: str) -> str:
    if artist and title:
        base = f"{artist} - {title}"
    elif title:
        base = title
    elif artist:
        base = f"{artist} - {fallback_basename}"
    else:
        base = fallback_basename
    base = sanitize_filename(base)
    if not base:
        base = "untitled"
    return base + ".md"

def ensure_unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    stem, suffix, parent = path.stem, path.suffix, path.parent
    i = 1
    while True:
        candidate = parent / f"{stem} ({i}){suffix}"
        if not candidate.exists():
            return candidate
        i += 1

def is_up_to_date(src: Path, dest: Path) -> bool:
    try:
        return dest.exists() and dest.stat().st_mtime >= src.stat().st_mtime
    except OSError:
        return False

def write_atomic(path: Path, data: str, encoding: str = "utf-8") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding=encoding, newline="\n") as f:
        f.write(data)
    os.replace(tmp, path)

def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None
