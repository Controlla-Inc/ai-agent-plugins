from pathlib import Path
import argparse, json, os, time, uuid
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Song Rebuild")
root = Path.home() / "Documents/Image-Line/FL Studio/Settings/Hardware/Song Rebuild"


def lock_request(lock):
    # Closing the handle releases the OS lock, including on process exit.
    if os.name == "nt":
        import msvcrt
        lock.seek(0)
        deadline = time.monotonic() + 4
        while True:
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                return
            except OSError as exc:
                if time.monotonic() > deadline:
                    raise RuntimeError("Another FL request holds the controller lock.") from exc
                time.sleep(.05)
    else:
        import fcntl
        fcntl.flock(lock, fcntl.LOCK_EX)


def query(action, index=0, **fields):
    if not root.is_dir():
        raise RuntimeError(f"Check the FL user data folder. Controller folder missing at {root}")
    with (root / "lock").open("a+b") as lock:
        lock_request(lock)
        nonce = uuid.uuid4().hex
        temp = root / "request.tmp"
        temp.write_text(
            json.dumps(
                dict(action=action, index=index, time=time.time(), id=nonce, **fields)
            )
        )
        # Windows can temporarily refuse replacement while FL reads the file.
        deadline = time.monotonic() + .6
        while True:
            try:
                temp.replace(root / "request.json")
                break
            except PermissionError:
                if time.monotonic() >= deadline:
                    raise
                time.sleep(.025)
        end = time.monotonic() + 3
        while time.monotonic() < end:
            time.sleep(0.05)
            for name in ("reply.json", "reply.tmp"):
                try:
                    r = json.loads((root / name).read_text())
                    if r.pop("id", None) == nonce:
                        return r
                except (FileNotFoundError, PermissionError, json.JSONDecodeError, UnicodeDecodeError):
                    continue
        raise RuntimeError(
            "No reply in 3s. Check FL Studio is open and Song Rebuild is enabled on its dedicated MIDI input."
        )


@mcp.tool()
def fl_state() -> dict:
    """Read FL Studio tempo, playback status and Channel Rack routing."""
    return query("state")


@mcp.tool()
def fl_parameters(channel: int) -> dict:
    """Read up to 100 parameters of a generator by global channel index."""
    return query("params", channel)


@mcp.tool()
def fl_serum(channel: int, param: int, expected: str, value: float) -> dict:
    """Set one named Serum parameter while stopped. Value is normalized from 0 to 1."""
    return query("serum", channel, param=param, expected=expected, value=value)


@mcp.tool()
def fl_layout(rows: list[list]) -> dict:
    """Label and route template rows [track, channel or -1, name, color integer]."""
    return query("layout", rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--controller-dir", type=Path, default=root)
    parser.add_argument("--check", action="store_true", help="Read FL state once and exit")
    args = parser.parse_args()
    root = args.controller_dir.expanduser().resolve()
    if args.check:
        try:
            state = fl_state()
        except (RuntimeError, OSError) as exc:
            raise SystemExit(str(exc)) from exc
        if "error" in state or not {"channels", "bpm", "playing"} <= state.keys():
            raise SystemExit(state.get("error", "Unexpected FL state"))
        print(json.dumps(state, indent=2))
    else:
        mcp.run(transport="stdio")
