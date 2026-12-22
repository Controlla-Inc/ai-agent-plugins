"""Preview or install a dedicated FL MIDI controller in the selected user data folder."""
import argparse
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def controller_folder(user_data):
    root = user_data.expanduser().resolve()
    if not (root / "Settings").is_dir():
        raise ValueError("Choose the FL Studio user data folder containing Settings. Open FL once first.")
    return root / "Settings" / "Hardware" / "Song Rebuild"


def prepare(user_data, install=False):
    folder = controller_folder(user_data)
    if folder.is_symlink() or getattr(folder, "is_junction", lambda: False)():
        raise ValueError("Check the destination. The controller directory is a link.")
    source = (HERE / "device_Rebuild.py").read_text(encoding="utf-8")
    lines = source.splitlines()
    if sum(line.startswith("ROOT = ") for line in lines) != 1:
        raise ValueError("Unexpected controller template")
    # FL executes this script as a string and may not provide __file__.
    lines = ["ROOT = " + ascii(str(folder)) if line.startswith("ROOT = ") else line
             for line in lines]
    data = ("\n".join(lines)+"\n").encode("utf-8")
    compile(data, "device_Rebuild.py", "exec")
    planned = {"device_Rebuild.py":data, "LICENSE":(HERE/"LICENSE").read_bytes()}
    if folder.exists():
        for item in folder.glob("device_*.py"):
            if item.name != "device_Rebuild.py":
                raise FileExistsError("A different controller already uses this folder")
    missing = []
    for name, payload in planned.items():
        target = folder / name
        if target.is_symlink() or (target.exists() and target.read_bytes() != payload):
            raise FileExistsError(f"Existing file differs. Review and back up first: {target}")
        if not target.exists():
            missing.append(name)
    if install:
        folder.mkdir(parents=True, exist_ok=True)
        for name in reversed(missing):
            with (folder/name).open("xb") as f:
                f.write(planned[name])
    return folder, missing


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user-data", type=Path, required=True, help="Exact FL user data folder")
    parser.add_argument("--install", action="store_true", help="Create missing files only")
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Run this setup on Windows. For macOS see references/connection.md.")
    try:
        folder, missing = prepare(args.user_data, args.install)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("Controller folder:", folder)
    if not missing:
        print("Matching controller already installed.")
    elif args.install:
        print("Created", ", ".join(missing))
    else:
        print("Preview only. Would create", ", ".join(missing))
    print("Python:",sys.executable)
    print("MCP server:", HERE / "server.py")


if __name__ == "__main__":
    main()
