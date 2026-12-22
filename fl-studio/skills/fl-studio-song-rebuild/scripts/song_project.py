"""Build a playable FL Studio project from a folder of prepared parts and the full starter.

Prepared folder (everything is optional except at least one MIDI part):
  MIDI/Drums.mid Percussion.mid Bass.mid Chords.mid Lead.mid Pad.mid Pluck.mid "Vocal chops.mid"
  Kit/36 kick.wav 38 snare.wav 42 hat.wav, plus other pads named by MIDI note
  Chops/36.wav ... 51.wav
  Sounds/Bass.vst3preset Chords, Lead, Pad, Pluck (Serum 2 states from serum_render.py)
  lead.wav bgv.wav aligned to the start of the song

The result is a new folder holding the project and every sample it uses.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import struct
import subprocess
import wave

import mido

import arrange_audition
import live_arrange as rack
from ffmpeg_path import ffmpeg
from prepare_midi import absolute, notes, track_from
from section_copy import check, events, fields, number, text_event
from serum_pattern import chunks
from split_drums import var

STARTER = Path(__file__).resolve().parent.parent / "assets/Song Rebuild Starter.flp"
ROLES = {"Percussion": 0, "Drums": 1, "Bass": 2, "Chords": 3, "Vocal chops": 4, "Lead": 5, "Pad": 6, "Pluck": 7}
SYNTHS = ("Bass", "Chords", "Lead", "Pad", "Pluck")
MAIN = {36: 1, 38: 10, 42: 11}
VOCALS = {8: ("lead.wav", "Empty lead.wav"), 9: ("bgv.wav", "Empty backing.wav")}


def pads(state):
    """Map each FPC pad's MIDI note to the byte ranges of its sample paths."""
    text = list(re.finditer(rb"(?:[\x20-\x7e]\x00){3,}", state))
    found, note = {}, None
    for m in text:
        if m.group().endswith(".wav".encode("utf-16le")):
            if note is not None:
                found[note].append((m.start(), m.end()))
        elif m.start() >= 64:
            key = struct.unpack_from("<i", state, m.start() - 64)[0]
            note = key if 0 <= key < 128 and key not in found else None
            if note is not None:
                found[note] = []
    return {k: v for k, v in found.items() if v}


def assign_pads(state, wanted):
    """Give every wanted note a pad by renumbering pads whose own note is not needed."""
    layout = pads(state)
    spare = [k for k in layout if k not in wanted]
    missing = sorted(set(wanted) - set(layout))
    check(len(missing) <= len(spare), "FPC has 16 pads. Use fewer different notes")
    for old, new in zip(spare, missing):
        label = max(m.start() for m in re.finditer(rb"(?:[\x20-\x7e]\x00){3,}", state[:layout[old][0][0]])
                    if not m.group().endswith(".wav".encode("utf-16le")))
        check(struct.unpack_from("<i", state, label - 64)[0] == old, "Unexpected pad layout")
        state = state[:label - 64] + struct.pack("<i", new) + state[label - 60:]
    check(set(wanted) <= set(pads(state)), "Pad notes were not set")
    return state


def convert(source, target, frames=None):
    """Write 48 kHz stereo PCM. With frames, pad or trim silence to that exact length."""
    chain = "aresample=48000" + (f",apad=whole_len={frames},atrim=end_sample={frames}" if frames else "")
    subprocess.run([ffmpeg() or "ffmpeg", "-nostdin", "-v", "error", "-n", "-i", str(source), "-vn", "-ac", "2",
                    "-af", chain, "-ar", "48000", "-c:a", "pcm_s16le", str(target)], check=True)


def seconds(source, work):
    probe = work / "probe.wav"
    convert(source, probe)
    with wave.open(str(probe)) as w:
        length = w.getnframes() / 48000
    probe.unlink()
    return length


def by_note(folder):
    result = {}
    for f in sorted(folder.glob("*.wav")) if folder.is_dir() else []:
        m = re.match(r"\d+", f.name)
        check(m, f"Start the filename with its MIDI note: {f.name}")
        check(int(m.group()) not in result, f"Two samples for note {m.group()} in {folder.name}")
        result[int(m.group())] = f
    return result


def load_part(path, bpm):
    """Return notes as 96 PPQ rows, folding every track into one."""
    midi = rack.midi_file(path, bpm)
    merged = mido.merge_tracks(midi.tracks)
    if any(m.type == "pitchwheel" and m.pitch for m in merged):
        print(f"NOTE: {path.name} has pitch bends. Only notes are placed. Recreate the bends in FL.")
    if any(m.type == "control_change" and m.control == 64 and m.value >= 64 for m in merged):
        print(f"NOTE: {path.name} uses the sustain pedal. Extend its note lengths if parts sound short.")
    rows = {}
    for start, stop, pitch, velocity, _ in notes(merged):
        a, z = (round(t * 96 / midi.ticks_per_beat) for t in (start, stop))
        key = (a, pitch)
        z, velocity = max(z, a + 1), max(velocity, 1)
        rows[key] = (max(z, rows.get(key, (0, 0))[0]), max(velocity, rows.get(key, (0, 0))[1]))
    return [(a, z, n, v) for (a, n), (z, v) in sorted(rows.items())]


def write_part(path, rows, bpm):
    ev = [(0, mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))]
    last = {}
    for a, z, n, v in sorted(rows, reverse=True):       # stop a repeated note at its next hit
        z = min(z, last.get(n, z))
        last[n] = a
        ev += [(a, mido.Message("note_on", note=n, velocity=v)), (z, mido.Message("note_off", note=n))]
    midi = mido.MidiFile(type=0, ticks_per_beat=96)
    midi.tracks.append(track_from(ev))
    midi.save(path)


def fill_pads(state, samples, dest, prefix):
    layout = pads(state)
    for note, source in samples.items():
        spans = layout[note]
        length = (spans[0][1] - spans[0][0]) // 2
        base = f"{dest}{rack.os.sep}{prefix}{note} "
        room = length - len(base) - 4
        check(base.isascii() and room >= 6,
              f"FPC needs a shorter output folder with plain letters, at most {length - 10 - len(prefix) - len(str(note)) - 2} characters. Try a folder near the top of your drive.")
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        target = Path(base + (digest * 2)[:room] + ".wav")
        if not target.exists():
            convert(source, target)
        new = str(target).encode("utf-16le")
        for a, z in spans:
            check(z - a == len(new), "Unexpected pad path length")
            state = state[:a] + new + state[z:]
    return state


def set_sound(state, preset):
    """Replace the two Serum state chunks inside FL's plugin wrapper."""
    _, new = chunks(preset)
    for tag, replacement in zip((3, 2), new):
        for m in re.finditer(b"XferJson", state):
            t, n = struct.unpack_from("<IQ", state, m.start() - 12)
            if t == tag and m.start() + n <= len(state):
                state = state[:m.start() - 12] + struct.pack("<IQ", tag, len(replacement)) + replacement + state[m.start() + n:]
                break
        else:
            raise ValueError("Unexpected Serum wrapper")
    return state[:279] + struct.pack("<Q", len(state) - 287) + state[287:]


def prepare_rack(dest, kit, chops, sounds, percussion):
    data, e = rack.read_project(STARTER)
    out, ch = bytearray(data[:22]), None
    for j, (a, k, d) in enumerate(e):
        raw = data[a:e[j + 1][0] if j + 1 < len(e) else len(data)]
        if k == 64:
            ch = number(d)
        if k == 213:
            if ch == 4:
                d = fill_pads(assign_pads(d, set(chops)), chops, dest, "V")
            elif ch == 0:
                d = fill_pads(assign_pads(d, percussion), {n: f for n, f in kit.items() if n not in MAIN}, dest, "")
            elif ch in MAIN.values():
                d = fill_pads(d, {n: f for n, f in kit.items() if MAIN.get(n) == ch}, dest, "")
            else:
                role = next(r for r, c in ROLES.items() if c == ch)
                if role in sounds:
                    d = set_sound(d, sounds[role])
            raw = var(213, d)
        if k == 196:
            raw = text_event(196, str(dest / VOCALS[ch][1]))
        out += raw
    out[18:22] = struct.pack("<I", len(out) - 22)
    path = dest / "Rack.flp"
    path.write_bytes(out)
    return path


def build(source, dest, bpm, bars=None, sections=None, name=None):
    source, dest = source.expanduser().resolve(), dest.expanduser().resolve()
    check(source.is_dir(), "Choose the folder of prepared parts")
    check(not dest.exists(), "Choose a new output folder")
    check(20 <= bpm <= 400, "Check the tempo")
    name = name or dest.name
    known = {f"{r}.mid" for r in ROLES}
    unknown = [f.name for f in (source / "MIDI").glob("*.mid*") if f.name not in known]
    check(not unknown, f"Rename these MIDI files to one of {sorted(known)}: {unknown}")
    parts = {r: load_part(source / "MIDI" / f"{r}.mid", bpm) for r in ROLES if (source / "MIDI" / f"{r}.mid").is_file()}
    check(any(parts.values()), "No notes found in the MIDI folder")
    # Hits that are not kick, snare or closed hat belong on the percussion channel.
    extra = [r for r in parts.get("Drums", []) if r[2] not in MAIN]
    if extra:
        parts["Drums"] = [r for r in parts["Drums"] if r[2] in MAIN]
        parts["Percussion"] = parts.get("Percussion", []) + extra
        print(f"Moved {len(extra)} other drum hits to Percussion.")
    kit, chops = by_note(source / "Kit"), by_note(source / "Chops")
    sounds = {r: source / "Sounds" / f"{r}.vst3preset" for r in SYNTHS if (source / "Sounds" / f"{r}.vst3preset").is_file()}
    fpc = next(d for d in fields(list(events(STARTER.read_bytes())), 213) if len(d) == 28494)
    layout = pads(fpc)
    percussion = {r[2] for r in parts.get("Percussion", [])} | {n for n in kit if n not in MAIN}
    silent = percussion - set(layout) - set(kit)
    check(not silent, f"Percussion notes {sorted(silent)} have no factory sound. Add a sample for each to Kit, or change the notes")
    silent = {r[2] for r in parts.get("Vocal chops", [])} - set(chops)
    check(not silent, f"Vocal chops notes {sorted(silent)} have no sample in Chops")

    work = dest.with_name(dest.name + " (building)")
    check(not work.exists(), f"Remove the unfinished folder first: {work}")
    dest.mkdir(parents=True)
    work.mkdir()
    try:
        vocals = {n: source / n for n, _ in VOCALS.values() if (source / n).is_file()}
        lengths = {n: seconds(f, work) for n, f in vocals.items()}
        last = max([z for p in parts.values() for _, z, _, _ in p])
        needed = max(math.ceil(last / 384), math.ceil(max(lengths.values(), default=0) * bpm / 240 - .02))
        bars = bars or needed
        check(bars * 384 >= last, f"The MIDI needs at least {math.ceil(last / 384)} bars")
        frames = round(240 * bars * 48000 / bpm)
        for n, f in vocals.items():
            if lengths[n] > frames / 48000 + .05:
                print(f"NOTE: {n} runs past bar {bars} and was trimmed.")
            convert(f, dest / n, frames)
        for _, empty in VOCALS.values():
            shutil.copyfile(STARTER.parent / empty, dest / empty)
        (dest / "MIDI").mkdir()
        for role in ROLES:
            write_part(dest / "MIDI" / f"{role}.mid", parts.get(role, []), bpm)
        (dest / "Layout.json").write_text(json.dumps(ROLES))
        marks = mido.MidiTrack()
        at = 0
        for bar, label in sorted(sections or [(1, "Song")]):
            check(1 <= bar <= bars, f"Section {label} is outside the song")
            t = (bar - 1) * 384
            marks.append(mido.MetaMessage("marker", text=label, time=t - at))
            at = t
        midi = mido.MidiFile(type=0, ticks_per_beat=96)
        midi.tracks.append(marks)
        midi.save(dest / "Sections.mid")
        ready = prepare_rack(dest, kit, chops, sounds, percussion)
        project = dest / f"{name}.flp"
        arrange_audition.arrange(ready, dest, dest / "Sections.mid", project, bpm, bars, percussion, set(chops))
        ready.unlink()
        (dest / "Layout.json").unlink()
        (dest / "Sections.mid").unlink()
    except BaseException:
        shutil.rmtree(dest)                              # only ever a folder created above
        raise
    finally:
        shutil.rmtree(work)
    empty = [r for r in ROLES if not parts.get(r)]
    blank = [r for r in SYNTHS if parts.get(r) and r not in sounds]
    print(f"Project: {project}")
    print(f"{bars} bars at {bpm:g} BPM. Parts: {', '.join(r for r in ROLES if parts.get(r))}. Vocals: {', '.join(vocals) or 'none'}.")
    if empty:
        print("Empty channels:", ", ".join(empty))
    if blank:
        print("Still on Serum's plain Init sound:", ", ".join(blank))
    if parts.get("Drums") and not kit:
        print("Drums use FL's factory kit until you add Kit samples.")
    return project


def section(text):
    bar, _, label = text.partition(":")
    if not (bar.isdigit() and label.strip()):
        raise argparse.ArgumentTypeError('Use "bar:Name", for example "9:Verse"')
    return int(bar), label.strip()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", type=Path, help="Folder of prepared parts")
    p.add_argument("dest", type=Path, help="New folder for the finished project")
    p.add_argument("--bpm", type=float, required=True)
    p.add_argument("--bars", type=int)
    p.add_argument("--name", help="Project name. Defaults to the output folder name")
    p.add_argument("--sections", type=section, nargs="+", help='For example "1:Intro" "9:Verse"')
    try:
        build(**vars(p.parse_args()))
    except (ValueError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"Not built: {exc}")
