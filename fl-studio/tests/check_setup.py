"""Run guided setup in temporary folders. Leaves the login items and the Codex config alone."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

scripts = Path(sys.argv[1]).resolve() / "scripts"


def setup(user):
    run = subprocess.run([sys.executable, "-B", scripts / "guided_setup.py", "--no-service", "--no-codex",
                          "--user-data", user], capture_output=True, text=True, encoding="utf-8")
    return run.returncode, run.stdout + run.stderr


with tempfile.TemporaryDirectory() as tmp:
    user = Path(tmp) / "Music café 音楽" / "FL Studio"
    code, out = setup(user)
    assert code == 1 and "No FL Studio user data folder" in out, out
    assert not user.exists()
    (user / "Settings").mkdir(parents=True)
    for _ in range(2):
        code, out = setup(user)
        assert code == 0 and "PASS" in out and "LEFT FOR YOU" in out, out
    starter = user / "Projects/Templates/Song Rebuild Starter/Song Rebuild Starter.flp"
    device = user / "Settings/Hardware/Song Rebuild/device_Rebuild.py"
    assert starter.read_bytes() == (scripts.parent / "assets/Song Rebuild Starter.flp").read_bytes()
    starter.write_bytes(b"user edit")
    device.write_bytes(b"# user edit")
    code, out = setup(user)
    assert code == 1 and "FL controller not changed" in out, out
    assert starter.read_bytes() == b"user edit" and device.read_bytes() == b"# user edit"

sys.path.insert(0, str(scripts))
sys.dont_write_bytecode = True
from section_copy import events, fields
for project in (scripts.parent / "assets").glob("*.flp"):
    data = project.read_bytes()
    parsed = list(events(data))
    assert fields(parsed, 200) == [b"\0\0"] and fields(parsed, 202) == [b"\0\0"], "Licence or folder left in starter"
    assert not fields(parsed, 224)
    for word in ("/users/", "c:\\users"):
        assert word.encode() not in data.lower() and word.encode("utf-16le") not in data.lower()
print("PASS", sys.platform, "guided setup: missing FL, repeat runs, user edits kept, clean starter")
