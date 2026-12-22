"""Read local Serum 2 metadata without loading audio or exporting preset content."""

import argparse, json
from pathlib import Path


def scan(root):
    import zstandard, cbor2

    for f in sorted(root.rglob("*.SerumPreset")):
        with f.open("rb") as stream:
            b = stream.read(32 * 1024 * 1024)
        row = dict(
            name=f.stem,
            folder=f.parent.relative_to(root).as_posix(),
            tags=[],
            attack=None,
            release=None,
            filter=None,
        )
        try:
            if b[:9] != b"XferJson\0":
                raise ValueError("header")
            end = 17 + int.from_bytes(b[9:17], "little")
            if end > 65536:
                raise ValueError("header length")
            h = json.loads(b[17:end])
            row["tags"] = h.get("tags", [])
            z = b.index(b"\x28\xb5\x2f\xfd", end)
            with zstandard.ZstdDecompressor().stream_reader(b[z:]) as reader:
                raw = reader.read(32 * 1024 * 1024 + 1)
            if len(raw) > 32 * 1024 * 1024:
                raise ValueError("large state")
            d = cbor2.loads(raw)
            env = d.get("Env0", {}).get("plainParams", {})
            for control in ["Attack", "Release"]:
                v = env.get("kParam" + control)
                if isinstance(v, (int, float)):
                    row[control.lower()] = round(1000 * v, 1)
            voice = d.get("VoiceFilter0")
            fil = voice.get("plainParams", {}) if isinstance(voice,dict) else {}
            if isinstance(fil,dict) and fil.get("kParamEnable"):
                row["filter"] = fil.get("kParamType")
        except Exception as e:
            row["partial"] = type(e).__name__
        yield row


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    a = p.parse_args()
    rows = list(scan(a.root))
    if not rows:
        raise ValueError("No .SerumPreset files found")
    with a.dest.open("x", encoding="utf-8") as stream:
        json.dump(rows, stream, ensure_ascii=False)
    print(len(rows), "files,", sum("partial" in r for r in rows), "partial")
