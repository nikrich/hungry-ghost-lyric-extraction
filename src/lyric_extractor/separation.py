import logging
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

def separate_vocals(input_audio: Path, work_dir: Optional[Path], logger: Optional[logging.Logger] = None) -> Optional[Path]:
    logger = logger or logging.getLogger(__name__)
    demucs_bin = shutil.which("demucs")
    if demucs_bin is None:
        try:
            import demucs  # noqa: F401
            cmd = [os.sys.executable, "-m", "demucs.separate"]
        except Exception:
            logger.warning("Demucs not available; proceeding without vocal separation.")
            return None
    else:
        cmd = [demucs_bin]

    tmp_root = work_dir or Path(tempfile.mkdtemp(prefix="demucs_"))
    out_dir = tmp_root / "demucs_out"
    out_dir.mkdir(parents=True, exist_ok=True)

    run_cmd = cmd + ["--two-stems=vocals", "-n", "htdemucs", "-o", str(out_dir), str(input_audio)]
    try:
        subprocess.run(run_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except Exception as e:
        logger.warning(f"Demucs failed: {e}. Falling back to raw audio.")
        return None

    vocals = None
    try:
        for p in out_dir.rglob("vocals.*"):
            if p.suffix.lower() in (".wav", ".mp3", ".flac"):
                vocals = p
                break
    except Exception:
        vocals = None

    if vocals is None:
        logger.warning("Vocal stem not found after demucs run. Falling back to raw audio.")
        return None

    return vocals
