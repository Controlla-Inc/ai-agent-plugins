"""Build a synthetic song with the full starter and read every part back from the project."""
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

import mido

skill = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(skill / "scripts"))
sys.dont_write_bytecode = True
import live_arrange as rack
import song_project
from section_copy import fields
from split_drums import audit


def tone(path, seconds):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, 44100, 0, "NONE", ""))
        w.writeframes(b"\x00\x10\x00\xf0" * int(seconds * 22050))


def part(path, pitches, ppq=480, tracks=1, bpm=128):
    path.parent.mkdir(parents=True, exist_ok=True)
    m = mido.MidiFile(ticks_per_beat=ppq)
    m.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm))]))
    for t in range(tracks):
        tr = mido.MidiTrack()
        for beat in range(32):
            p = pitches[(beat + t) % len(pitches)]
            tr += [mido.Message("note_on", note=p, velocity=80), mido.Message("note_off", note=p, time=ppq)]
        m.tracks.append(tr)
    m.save(path)


def refused(text, *args, **kw):
    try:
        song_project.build(*args, **kw)
    except ValueError as exc:
        assert text in str(exc), exc
    else:
        raise AssertionError("Expected refusal: " + text)


with tempfile.TemporaryDirectory() as tmp:
    # Short plain path, because FPC stores fixed-length sample paths.
    tmp = Path(sys.argv[2] if len(sys.argv) > 2 else tmp).resolve()
    src = tmp / "in"
    part(src / "MIDI/Drums.mid", [36, 38, 42, 46])
    part(src / "MIDI/Percussion.mid", [39, 41])
    part(src / "MIDI/Vocal chops.mid", [60, 61, 62])
    for role, pitch in (("Bass", 36), ("Chords", 60), ("Lead", 72), ("Pad", 55), ("Pluck", 79)):
        part(src / f"MIDI/{role}.mid", [pitch, pitch + 3], tracks=2 if role == "Chords" else 1)
    for name in ("36 kick", "38 snare", "42 hat", "39 clap", "41 tom"):
        tone(src / f"Kit/{name}.wav", .2)
    for n in (60, 61, 62):
        tone(src / f"Chops/{n}.wav", .3)
    tone(src / "lead.wav", 5)
    out = song_project.build(src, tmp / "o", 128, None, [(1, "Intro"), (5, "Drop")])
    data, e = rack.read_project(out)
    count = {}
    for row in audit(e).elements():
        ch = rack.number(row[6:8])
        count[ch] = count.get(ch, 0) + 1
    assert count == {0: 32 + 8, 1: 8, 10: 8, 11: 8, 2: 32, 3: 64, 4: 32, 5: 32, 6: 32, 7: 32}, count
    names = [d.decode("utf-16le").rstrip("\0") for d in fields(e, 205)]
    assert names == ["Intro", "Drop"], names
    states = [d for d in fields(e, 213) if len(d) == 28494]
    assert {60, 61, 62} <= set(song_project.pads(states[2])) and {39, 41, 46} <= set(song_project.pads(states[0]))
    for state in states:
        for spans in song_project.pads(state).values():
            for a, z in spans:
                p = state[a:z].decode("utf-16le")
                assert p.startswith("%FLStudioFactoryData%") or Path(p).is_file(), p
    with wave.open(str(tmp / "o/lead.wav")) as w:
        assert w.getnframes() == 48000 * 15 and w.getnchannels() == 2
    refused("new output folder", src, tmp / "o", 128)
    refused("Tempo mismatch", src, tmp / "p", 100)
    (src / "Chops/62.wav").unlink()
    refused("have no sample in Chops", src, tmp / "p", 128)
    (src / "MIDI/Vocal chops.mid").unlink()
    refused("shorter output folder", src, tmp / ("x" * 90), 128)
    assert not (tmp / ("x" * 90)).exists() and not (tmp / "p").exists()
    (src / "MIDI/Bass.mid").rename(src / "MIDI/bassline.mid")
    refused("Rename these MIDI files", src, tmp / "p", 128)
print("PASS", sys.platform, "song project: all parts, pad notes, samples, vocals, sections and refusals")
