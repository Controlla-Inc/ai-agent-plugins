"""Finish guided setup: offline test, FL controller, MIDI ports, starter project and Codex registration.

Run through setup_mac.sh or setup_windows.cmd, which prepare this Python environment first.
Safe to repeat. Existing files and registrations that differ are reported and left alone.
"""
import argparse
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import setup_windows

LABEL = "xyz.controlla.fl-rebuild-midi"
STARTER = "Song Rebuild Starter"
WINDOWS = os.name == "nt"
MAC = sys.platform == "darwin"
todo, failed = [], []


def say(status, message):
    print(f"[{status}] {message}", flush=True)


def fail(message, fix):
    say("NEEDS ATTENTION", message)
    failed.append(fix)


def documents():
    if WINDOWS:
        import winreg
        try:
            key = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as k:
                return Path(os.path.expandvars(winreg.QueryValueEx(k, "Personal")[0]))
        except OSError:
            pass
    return Path.home() / "Documents"


def install_ffmpeg():
    import ffmpeg_path
    if not ffmpeg_path.ffmpeg():
        import imageio_ffmpeg
        target = Path(sys.executable).parent / ("ffmpeg.exe" if WINDOWS else "ffmpeg")
        shutil.copy(imageio_ffmpeg.get_ffmpeg_exe(), target)
        target.chmod(0o755)
    say("OK", f"FFmpeg: {ffmpeg_path.ffmpeg()}")


def offline_test():
    run = subprocess.run([sys.executable, "-B", str(HERE / "smoke_test.py")], capture_output=True, text=True)
    if run.returncode:
        fail("Offline test failed.\n" + (run.stderr or run.stdout)[-800:], "Fix the offline test error, then run setup again.")
    else:
        say("OK", run.stdout.strip().splitlines()[-1])


def install_controller(user):
    try:
        folder, missing = setup_windows.prepare(user, True)
    except (OSError, ValueError) as exc:
        folder = setup_windows.controller_folder(user)
        script = folder / "device_Rebuild.py"
        # Earlier manual installs copied the default script unchanged.
        default = Path.home() / "Documents/Image-Line/FL Studio/Settings/Hardware/Song Rebuild"
        if (script.is_file() and folder == default.resolve()
                and script.read_bytes() == (HERE / "device_Rebuild.py").read_bytes()):
            say("OK", "FL controller was already installed by hand.")
            return folder
        fail(f"FL controller not changed: {exc}", "Back up and move the old Song Rebuild folder out of Hardware, then run setup again.")
        return None
    say("OK", "FL controller installed." if missing else "FL controller already installed.")
    return folder


def install_starter(user):
    target = user / "Projects/Templates" / STARTER / f"{STARTER}.flp"
    if target.exists():
        say("OK", "Starter template already there. Left as it is.")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    for name in ("Empty lead.wav", "Empty backing.wav", target.name):
        shutil.copyfile(HERE.parent / "assets" / name, target.parent / name)
    say("OK", f"Starter template added: {target}")


def mac_ports(state):
    sys_ports = [sys.executable, "-B", str(HERE / "midi_ports.py"), "--list"]
    listed = lambda: "Rebuild In" in subprocess.run(sys_ports, capture_output=True, text=True).stdout.splitlines()
    # Copied beside the environment so updating the skill cannot break the login item.
    script = state / "midi_ports.py"
    shutil.copyfile(HERE / "midi_ports.py", script)
    plist = Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist"
    wanted = plistlib.dumps(dict(Label=LABEL, ProgramArguments=[sys.executable, str(script)], RunAtLoad=True,
                                 StandardOutPath=str(state / "midi.log"), StandardErrorPath=str(state / "midi.log")))
    domain = f"gui/{os.getuid()}"
    if not (plist.is_file() and plist.read_bytes() == wanted and listed()):
        plist.parent.mkdir(parents=True, exist_ok=True)
        plist.write_bytes(wanted)
        subprocess.run(["launchctl", "bootout", f"{domain}/{LABEL}"], capture_output=True)
        for _ in range(10):
            run = subprocess.run(["launchctl", "bootstrap", domain, str(plist)], capture_output=True, text=True)
            if run.returncode == 0:
                break
            time.sleep(.5)
        end = time.monotonic() + 10
        while not listed() and time.monotonic() < end:
            time.sleep(.3)
    if listed():
        say("OK", "MIDI port Rebuild In is open and will reopen at login.")
    else:
        fail("The Rebuild In MIDI port did not open.", f"Read {state / 'midi.log'}, then run setup again.")


def find_codex():
    found = shutil.which("codex")
    if found:
        return found
    for app in ("ChatGPT", "Codex"):
        for tail in ("codex-cli/bin/codex", "codex"):
            for root in (Path("/Applications"), Path.home() / "Applications"):
                path = root / f"{app}.app/Contents/Resources" / tail
                if path.is_file():
                    return str(path)
    return None


def register(folder):
    command = [sys.executable, str(HERE / "server.py"), "--controller-dir", str(folder)]
    codex = find_codex()
    if not codex:
        fail("Could not find the Codex command to register the FL connection.",
             "In the app's MCP settings add a local (stdio) server named flstudio.\n"
             f"     Command: {command[0]}\n     Arguments, one per line:\n       " + "\n       ".join(command[1:]))
        return
    have = subprocess.run([codex, "mcp", "get", "flstudio"], capture_output=True, text=True)
    if have.returncode == 0:
        if str(HERE / "server.py") in have.stdout:
            say("OK", "FL connection already registered with Codex.")
        else:
            say("OK", "A connection named flstudio already exists. Left as it is.")
        return
    run = subprocess.run([codex, "mcp", "add", "flstudio", "--", *command], capture_output=True, text=True)
    if run.returncode:
        fail("Codex refused the registration: " + run.stderr.strip()[-300:], "Register flstudio by hand. See the connection guide.")
    else:
        say("OK", "FL connection registered with Codex.")
        todo.append("Fully quit and reopen the ChatGPT/Codex app so it loads the FL connection, then return to this chat.")


def check(folder):
    run = subprocess.run([sys.executable, "-B", str(HERE / "server.py"), "--controller-dir", str(folder), "--check"],
                         capture_output=True, text=True)
    if run.returncode:
        say("NOT CONNECTED", run.stderr.strip())
        raise SystemExit(1)
    print(run.stdout)
    say("CONNECTED", "FL Studio answered.")


def remove(user):
    if MAC:
        subprocess.run(["launchctl", "bootout", f"gui/{os.getuid()}/{LABEL}"], capture_output=True)
        (Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist").unlink(missing_ok=True)
        say("OK", "MIDI login item removed.")
    codex = find_codex()
    if codex:
        have = subprocess.run([codex, "mcp", "get", "flstudio"], capture_output=True, text=True)
        if have.returncode == 0 and str(HERE / "server.py") in have.stdout:
            subprocess.run([codex, "mcp", "remove", "flstudio"], capture_output=True)
            say("OK", "Codex registration removed.")
    print("Left in place for you to delete if you like:")
    print("  ", Path(sys.executable).parent.parent.parent)
    print("  ", user / "Settings/Hardware/Song Rebuild")
    print("  ", user / "Projects/Templates" / STARTER)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user-data", type=Path, help="FL Studio user data folder, if it was moved")
    parser.add_argument("--check", action="store_true", help="Only test the live FL connection")
    parser.add_argument("--remove", action="store_true", help="Remove the login item and Codex registration")
    parser.add_argument("--no-service", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--no-codex", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    user = (args.user_data or documents() / "Image-Line/FL Studio").expanduser().resolve()
    if args.check:
        return check(user / "Settings/Hardware/Song Rebuild")
    if args.remove:
        return remove(user)
    state = Path(sys.executable).parent.parent.parent
    install_ffmpeg()
    offline_test()
    if not (user / "Settings").is_dir():
        fail(f"No FL Studio user data folder at {user}.",
             "Install FL Studio and open it once. If the folder was moved, find it under Options > File settings and run setup again with --user-data \"that folder\".")
    else:
        folder = install_controller(user)
        install_starter(user)
        if MAC and not args.no_service:
            mac_ports(state)
        if folder and not args.no_codex:
            register(folder)
        if WINDOWS:
            todo.append("Create a virtual MIDI port named Rebuild In. See step 3 of references/windows.md.")
        todo.extend([
            "Save your work, then open or restart FL Studio.",
            "In FL press F10 for MIDI settings. Under Input click Rebuild In, turn on Enable, and set Controller type to Song Rebuild.",
            f"Choose File > New from template > {STARTER}. If Serum 2 is missing, FL will say so.",
            "Tell Codex you are done. It will run this setup with --check to confirm that FL answers.",
        ])
    if failed:
        print("\nFIX FIRST")
        for n, line in enumerate(failed, 1):
            print(f"  {n}. {line}")
        raise SystemExit(1)
    print("\nLEFT FOR YOU (guide the user through these one at a time)")
    for n, line in enumerate(todo, 1):
        print(f"  {n}. {line}")


if __name__ == "__main__":
    main()
