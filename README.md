# Hungry Ghost Lyric Extraction

A Python CLI that transcribes MP3 tracks to Markdown lyrics using local models (faster-whisper, no external APIs). Optionally separate vocals with demucs for improved ASR.

## Requirements

- macOS with zsh
- Python 3.11
- ffmpeg for audio decoding (brew install ffmpeg)
- Optional for vocal separation: demucs and PyTorch

## Quickstart

```bash
# In project root
make install
# Optional: for vocal separation
make install-optional
# Verify CLI
. .venv/bin/activate
lyrics-extract --help
```

## ffmpeg on macOS

```bash
brew install ffmpeg
```

## Usage

```bash
# Transcribe all MP3s under a directory recursively into ./output
lyrics-extract /path/to/music

# Custom output directory, balanced preset
lyrics-extract /path/to/music -o output --speed-vs-accuracy balanced

# Use a specific model and compute type
lyrics-extract /path/to/music --model small --compute-type int8_float16

# Enable vocal separation (requires demucs and torch)
lyrics-extract /path/to/music --vocal-separation

# Use multiple workers cautiously (each worker loads a model)
lyrics-extract /path/to/music -j 2
```

### Options of interest

- --model tiny|base|small|medium|large-v3
- --compute-type int8|int8_float16|float16|float32
- --speed-vs-accuracy fast|balanced|accurate
- --language en (omit to auto-detect)
- --pattern default is *.mp3, case-insensitive
- --recursive or --no-recursive
- --overwrite to force regeneration
- -j, --num-workers for per-file parallelism

## Output

- Writes one Markdown file per input track under output by default.
- Filename: Artist - Title.md from ID3 tags, fallback to the base filename.
- YAML frontmatter includes: title, artist, album, duration, source_file, model, language, transcribed_at.
- Lyrics body uses ASR segments to form line breaks. Timestamps are included in square brackets before lines.

## Notes and caveats

- The first run will download the Whisper model. Larger models are slower and consume more memory.
- macOS CPU runs are supported; if you have a GPU or Apple Silicon, some compute types can be faster.
- demucs and torch are optional and heavy; only install when using --vocal-separation.
- Ensure ffmpeg is installed and in PATH.

## Troubleshooting

- ffmpeg not found: brew install ffmpeg, then restart your shell.
- Model download too slow: try --speed-vs-accuracy fast
- Memory errors: choose a smaller model size.
- demucs unavailable: the CLI will warn and fall back to raw audio.
