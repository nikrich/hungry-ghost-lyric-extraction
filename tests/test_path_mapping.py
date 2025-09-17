from pathlib import Path

from lyric_extractor.io_utils import build_output_filename, ensure_unique_path, sanitize_filename

def test_sanitize_filename_basic():
    assert sanitize_filename('Artist: "Foo/Bar"*?') == "Artist Foo Bar"

def test_build_output_filename_artist_title():
    name = build_output_filename("Artist", "Title", "fallback")
    assert name.endswith(".md")
    assert name.startswith("Artist - Title")

def test_ensure_unique_path(tmp_path: Path):
    p1 = tmp_path / "song.md"
    p1.write_text("a", encoding="utf-8")
    uniq = ensure_unique_path(p1)
    assert uniq != p1
    assert uniq.name == "song (1).md"
