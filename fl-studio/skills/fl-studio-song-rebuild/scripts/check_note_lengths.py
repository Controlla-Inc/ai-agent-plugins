"""Report gate lengths in a single-tempo MIDI part and flag collapsed notes."""
import argparse
from statistics import median
from pathlib import Path
import mido
from prepare_midi import notes

def check_lengths(path, bpm=None, limit_ms=25, fraction=.75):
    midi = mido.MidiFile(path)
    tempos = {m.tempo for tr in midi.tracks for m in tr if m.type == 'set_tempo'}
    if bpm is None:
        if len(tempos) != 1:
            raise ValueError("Use a constant-tempo part or specify a project BPM")
        bpm = mido.tempo2bpm(tempos.pop())
    if bpm <= 0 or limit_ms <= 0 or not 0 < fraction <= 1:
        raise ValueError("Check BPM, short-note threshold and fraction")
    ticks = [end-start for tr in midi.tracks for start,end,*_ in notes(tr)]
    if not ticks or min(ticks) <= 0:
        raise ValueError("Missing or non-positive note lengths")
    ms = [60000*t/bpm/midi.ticks_per_beat for t in ticks]
    short = sum(t <= limit_ms for t in ms)/len(ms)
    print(f"{path.name} | {len(ms)} notes | min / median / max ms {min(ms):.1f} / {median(ms):.1f} / {max(ms):.1f} | {short:.1%} at or below {limit_ms:g} ms")
    return short < fraction

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths', type=Path, nargs='+')
    parser.add_argument('--bpm', type=float)
    parser.add_argument('--limit-ms', type=float, default=25)
    parser.add_argument('--fraction', type=float, default=.75)
    a = parser.parse_args()
    if not all([check_lengths(p,a.bpm,a.limit_ms,a.fraction) for p in a.paths]):
        raise SystemExit("Review the original note gates before rendering. Percussion or deliberately gated parts can legitimately be this short.")
