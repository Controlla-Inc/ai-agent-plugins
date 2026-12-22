"""Build a separate 4-bar test on the exact 26.2.3 starter. Refuse mismatched wrappers."""

from fpc_test import events, size
from prepare_midi import notes
from pathlib import Path
import argparse, struct, mido


def chunks(file):
    data = file.read_bytes()
    directory = struct.unpack_from("<Q", data, 40)[0]
    if data[:4] != b"VST3" or data[directory : directory + 8] != b"List\x02\0\0\0":
        raise ValueError("Expected a two-chunk VST3 preset")
    result = []
    for j, k in enumerate([b"Comp", b"Cont"]):
        tag, a, n = struct.unpack_from("<4sQQ", data, directory + 8 + j * 20)
        if tag != k or a + n > directory or not data[a : a + n].startswith(b"XferJson"):
            raise ValueError("Unexpected component")
        result.append(data[a : a + n])
    return data[8:40], result


def build(template, init, patch, midi, dest, bpm):
    src = template.read_bytes()
    e = list(events(src))
    if (
        not src.startswith(b"FLhd")
        or src[12:14] != b"\x60\0"
        or not e[0][2].startswith(b"26.2.3.")
        or any(k in (65, 224) or (k == 233 and d) for _, k, d in e)
    ):
        raise ValueError("Expected blank Song Rebuild template, FL 26.2.3, 96 PPQ")
    cid, old = chunks(init)
    cid2, new = chunks(patch)
    if cid != cid2 or not 20 <= bpm <= 400:
        raise ValueError("Class ID or tempo mismatch")
    a, d = [(p, d) for p, i, d in e if i == 213][1]
    if (
        [int.from_bytes(v, "little") for p, i, v in e if i == 64 and p < a] != [0, 1, 2]
        or b"Serum2.vst3" not in d
        or d[275:279] != struct.pack("<I", 53)
        or struct.unpack_from("<Q", d, 279)[0] != len(d) - 287
    ):
        raise ValueError("Wrong channel or wrapper")
    for tag, original, replacement in zip((3, 2), old, new):
        block = struct.pack("<IQ", tag, len(original)) + original
        if d.count(block) != 1:
            raise ValueError("Init state differs from your template")
        d = d.replace(block, struct.pack("<IQ", tag, len(replacement)) + replacement)
    d = d[:279] + struct.pack("<Q", len(d) - 287) + d[287:]
    stop = next(i for i, k, v in e if i > a)
    b = src[: a + 1] + size(len(d)) + d + src[stop:]
    m = mido.MidiFile(midi)
    if len(m.tracks) != 1 or m.ticks_per_beat != 96:
        raise ValueError("One 96 PPQ track required")
    seq = sorted(notes(m.tracks[0]))
    if not seq or max(n[1] for n in seq) > 1536:
        raise ValueError("Use a four-bar excerpt")
    packed = b"".join(
        struct.pack(
            "<IHHII8B", t, 0x4000, 2, end - t, n, 120, 0, 64, 0, 64, v, 128, 128
        )
        for t, end, n, v, c in seq
    )
    pos = next(p for p, k, v in e if k == 156) + 1
    b = b[:pos] + struct.pack("<I", bpm * 1000) + b[pos + 4 :]
    pos = next(p for p, k, v in e if k == 216 and not v) + 2
    b = b[:pos] + b"\x41\x01\x00\xe0" + size(len(packed)) + packed + b[pos:]
    b = b[:18] + struct.pack("<I", len(b) - 22) + b[22:]
    check = list(events(b))
    assert [v for p, k, v in check if k == 224] == [packed]
    assert [v for p, k, v in check if k == 213] == [
        d if p == a else v for p, k, v in e if k == 213
    ]
    with dest.open("xb") as file:
        file.write(b)
    print(len(seq), "notes, two matching Serum state chunks. Verify in Pattern 1.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for x in ("template", "init", "patch", "midi", "dest"):
        p.add_argument(x, type=Path)
    p.add_argument("--bpm", type=int, required=True)
    build(**vars(p.parse_args()))
