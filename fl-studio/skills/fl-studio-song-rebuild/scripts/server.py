from pathlib import Path
import fcntl, time, uuid, json
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Song Rebuild")
root = Path.home() / "Documents/Image-Line/FL Studio/Settings/Hardware/Song Rebuild"


def query(action, index=0, **fields):
    with (root / "lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        nonce = uuid.uuid4().hex
        temp = root / "request.tmp"
        temp.write_text(
            json.dumps(
                dict(action=action, index=index, time=time.time(), id=nonce, **fields)
            )
        )
        temp.replace(root / "request.json")
        end = time.monotonic() + 3
        while time.monotonic() < end:
            time.sleep(0.05)
            for name in ("reply.json", "reply.tmp"):
                try:
                    r = json.loads((root / name).read_text())
                    if r.pop("id", None) == nonce:
                        return r
                except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError):
                    continue
        raise RuntimeError(
            "No reply in 3s. Check FL Studio is open and Song Rebuild is enabled on Rebuild In."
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
    mcp.run(transport="stdio")
