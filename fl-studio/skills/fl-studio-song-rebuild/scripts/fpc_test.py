def events(b):
    p = 22
    while p < len(b):
        a = p
        i = b[p]
        p += 1
        if i == 172:
            i = 256 + int.from_bytes(b[p : p + 2], "little")
            p += 2
        if i < 192:
            n = 1 << (i // 64)
        else:
            n = k = 0
            while True:
                j = b[p]
                p += 1
                n |= (j & 127) << k
                k += 7
                if j < 128:
                    break
        d = b[p : p + n]
        p += n
        yield a, i, d
        assert p <= len(b)


import argparse, hashlib, struct, re, json, shutil
from pathlib import Path
import mido
from prepare_midi import notes, track_from


def size(n):
    return bytes([n]) if n < 128 else bytes([128 + n % 128]) + size(n // 128)


def build(template, kit, dest, first, bpm, pickup=0):
    # Conservative fixture generator for the 26.2.3 Song Rebuild layout only.
    if dest.exists():
        raise ValueError("Choose a new test folder")
    if first < 1 or not 20 <= bpm <= 400:
        raise ValueError("Check bar and tempo")
    b = template.read_bytes()
    if (
        b[:4] != b"FLhd"
        or b[12:14] != b"\x60\0"
        or len(b) != 22 + int.from_bytes(b[18:22], "little")
    ):
        raise ValueError("Expected 96 PPQ FLP")
    e = list(events(b))

    def one(i):
        (a,) = [(p, d) for p, k, d in e if k == i]
        return a

    if not one(199)[1].startswith(b"26.2.3.") or any(
        i in (65, 224) or (i == 233 and d) for a, i, d in e
    ):
        raise ValueError("Requires empty FL 26.2.3 pattern and Playlist")
    a, data = next((a, d) for a, i, d in e if i == 213)
    if len(data) != 28494 or [
        int.from_bytes(d, "little") for p, k, d in e if k == 64 and p < a
    ] != [0, 1]:
        raise ValueError("Requires original FPC at channel index 1")
    raw = mido.MidiFile(kit / "CV.mid")
    ppq = raw.ticks_per_beat
    start = (first - 1) * 4 * ppq - pickup
    if start < 0 or not 0 <= pickup < ppq:
        raise ValueError("Invalid pickup")
    hits = sorted(
        (
            round((t - start) * 96 / ppq),
            min(1536, round((end - start) * 96 / ppq)),
            n,
            v,
        )
        for tr in raw.tracks
        for t, end, n, v, c in notes(tr)
        if c == 9 and start <= t < start + 16 * ppq
    )
    if any(t >= 1536 for t, end, n, v in hits):
        raise ValueError("Boundary hit rounded to next bar. Adjust pickup ticks.")
    if {h[2] for h in hits} != {36, 38, 42}:
        raise ValueError(
            "Require isolated kick, snare and closed hat on MIDI channel 10"
        )
    paths = {}
    for key, pos, label, layers in [
        (36, 1590, "Kick", 5),
        (38, 6704, "Snare", 4),
        (42, 3334, "Hat", 3),
    ]:
        if struct.unpack_from("<i", data, pos - 64)[0] != key:
            raise ValueError("Unexpected pad map")
        (src,) = kit.glob(str(key) + " *.wav")
        found = list(re.finditer(rb"%\x00(?:[ -~]\x00)+?w\x00a\x00v\x00", data[pos:]))[
            :layers
        ]
        if len(found) != layers:
            raise ValueError("Missing layer")
        old = found[0].group().decode("utf-16le")
        base = str(dest.resolve() / f"{key} {label} ")
        limit = len(old) - len(base) - 4
        if not 2 <= limit <= 64 or not base.isascii():
            raise ValueError("Use a shorter ASCII test directory")
        target = Path(
            base + hashlib.sha256(src.read_bytes()).hexdigest()[:limit] + ".wav"
        )
        for m in found:
            st = pos + m.start()
            end = pos + m.end()
            if end - st != len(str(target)) * 2 or label not in m.group().decode(
                "utf-16le"
            ):
                raise ValueError("Unexpected layer")
            data = data[:st] + str(target).encode("utf-16le") + data[end:]
        paths[key] = (src, target)
    at = a + 1 + len(size(len(data)))
    b = b[:at] + data + b[at + len(data) :]
    seq = []
    packed = bytearray()
    for t, end, n, v in hits:
        end = max(t + 1, end)
        seq.extend(
            [
                (t, mido.Message("note_on", channel=9, note=n, velocity=v)),
                (end, mido.Message("note_off", channel=9, note=n, velocity=0)),
            ]
        )
        packed.extend(
            struct.pack(
                "<IHHII8B", t, 0x4000, 1, end - t, n, 120, 0, 64, 0, 64, v, 128, 128
            )
        )
    seq.append((0, mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm))))
    seq.append((1536, mido.MetaMessage("end_of_track")))
    mid = mido.MidiFile(type=0, ticks_per_beat=96)
    mid.tracks.append(track_from(seq))
    pos = one(156)[0] + 1
    b = b[:pos] + struct.pack("<I", bpm * 1000) + b[pos + 4 :]
    pos = one(216)[0] + 2
    b = b[:pos] + b"\x41\x01\x00\xe0" + size(len(packed)) + packed + b[pos:]
    b = b[:18] + struct.pack("<I", len(b) - 22) + b[22:]
    check = list(events(b))
    assert [d for _, i, d in check if i == 224] == [packed]
    dest.mkdir(parents=True)
    for src, target in paths.values():
        shutil.copyfile(src, target)
    mid.save(dest / "Drums.mid")
    assert sorted(
        (t, n, v)
        for t, end, n, v, c in notes(mido.MidiFile(dest / "Drums.mid").tracks[0])
    ) == sorted((t, n, v) for t, end, n, v in hits)
    (dest / "Drum Check.flp").write_bytes(b)
    print(len(hits), "verified MIDI hits. Audition pattern 1 in FL Studio.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for x in ["template", "kit", "destination"]:
        p.add_argument(x, type=Path)
    p.add_argument("--first-bar", type=int, required=True)
    p.add_argument("--bpm", type=int, required=True)
    p.add_argument("--pickup-ticks", type=int, default=0)
    a = p.parse_args()
    build(a.template, a.kit, a.destination, a.first_bar, a.bpm, a.pickup_ticks)
