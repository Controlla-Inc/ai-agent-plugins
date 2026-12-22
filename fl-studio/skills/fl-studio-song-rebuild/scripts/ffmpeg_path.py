"""Find FFmpeg on PATH or beside the Python that guided setup installed."""
import os
from pathlib import Path
import shutil
import sys


def ffmpeg():
    local = Path(sys.executable).parent / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")
    return shutil.which("ffmpeg") or (str(local) if local.is_file() else None)
