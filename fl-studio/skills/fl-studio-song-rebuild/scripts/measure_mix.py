"""Compare complete renders using FFmpeg's EBU R128 meter. No audio is modified."""
import argparse
import json
import re
import subprocess
from pathlib import Path
from ffmpeg_path import ffmpeg

def measure(path):
    result = subprocess.run(
        [ffmpeg() or "ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", str(path.resolve()),
         "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True)
    summary = result.stderr.rsplit("Summary:", 1)[-1]
    values = {}
    for field, name in (("I", "integrated_LUFS"), ("LRA", "range_LU"), ("Peak", "true_peak_dBTP")):
        match = re.search(r"^\s*" + field + r":\s+(-?\d+(?:\.\d+)?)\s", summary, re.M)
        if not match:
            raise ValueError(f"Missing or nonfinite {field} on {path.name}")
        values[name] = float(match[1])
    return values

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+", type=Path)
    files = parser.parse_args().files
    results = [{"file": p.name, **measure(p)} for p in files]
    for row in results:
        row["difference_from_first_LU"] = round(row["integrated_LUFS"] - results[0]["integrated_LUFS"], 1)
    print(json.dumps(results, indent=2))
