from pathlib import Path

from lyric_extractor.markdown import Segment, build_markdown

def test_build_markdown_contains_frontmatter():
    segs = [Segment(0.0, 1.0, "Hello"), Segment(1.2, 2.5, "World")]
    md = build_markdown(
        title="My Song",
        artist="An Artist",
        album=None,
        duration=125.0,
        source_file=Path("/music/a.mp3"),
        model_name="faster-whisper-tiny-int8",
        language="en",
        segments=segs,
        include_timestamps=False,
    )
    lines = md.splitlines()
    assert lines[0] == "---"
    assert "title: My Song" in md
    assert "artist: An Artist" in md
    assert "duration: 02:05" in md
    assert "Hello" in md and "World" in md
