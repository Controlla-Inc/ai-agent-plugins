"""Rebuild fl-studio-song-rebuild.zip from the source folder with stable timestamps."""
from pathlib import Path
import zipfile

root = Path(__file__).resolve().parent
skills = root / "skills"
with zipfile.ZipFile(root / "fl-studio-song-rebuild.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted((skills / "fl-studio-song-rebuild").rglob("*")):
        if f.is_file() and "__pycache__" not in f.parts and f.name != ".DS_Store":
            info = zipfile.ZipInfo(f.relative_to(skills).as_posix(), (1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            z.writestr(info, f.read_bytes(), zipfile.ZIP_DEFLATED)
