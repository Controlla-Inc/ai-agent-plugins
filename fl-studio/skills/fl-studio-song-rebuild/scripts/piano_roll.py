"""Convert one verified MIDI part to a self-contained FL Studio Piano Roll script."""

from pathlib import Path
import argparse
import mido
from prepare_midi import notes


def generate(src, dest, track):
    mid = mido.MidiFile(src)
    if mid.type == 2 or mid.ticks_per_beat <= 0 or not 0 <= track < len(mid.tracks):
        raise ValueError("Select a synchronous PPQ track by zero-based index")
    part = sorted(notes(mid.tracks[track]))
    if not part or len({r[4] for r in part}) != 1:
        raise ValueError("Choose a nonempty single-channel track")
    if any(n > 131 or n < 0 for _, _, n, _, _ in part):
        raise ValueError("Unsupported note")
    with dest.open("x", encoding="utf-8") as f:
        f.write("import flpianoroll as flp\n")
        f.write(
            f"PPQ={mid.ticks_per_beat}\nPART={[(t, end, n, v) for t, end, n, v, _ in part]!r}\n"
        )
        f.write("""
def apply(form=None):
    if flp.score.noteCount:
        raise ValueError("Use an empty Piano Roll to avoid doubling notes")
    scale=flp.score.PPQ/PPQ
    for t,end,n,v in PART:
        note=flp.Note()
        note.number=n
        note.time=round(t*scale)
        note.length=max(1,round(end*scale)-note.time)
        note.velocity=v/127.0
        flp.score.addNote(note)
""")
    print(len(part), "notes")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--track", required=True, type=int)
    a = p.parse_args()
    generate(a.source, a.dest, a.track)
