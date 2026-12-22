"""Run a temporary offline reference and MIDI test without FL Studio or user files."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import wave

from ffmpeg_path import ffmpeg

if not ffmpeg():
    raise SystemExit("Install FFmpeg and make its ffmpeg executable available on PATH.")
try:
    import mido
    import numpy as np
    from song_intake import run
    from reference_sections import make
    from grid_midi import prepare
    from check_note_lengths import check_lengths
except ModuleNotFoundError as exc:
    raise SystemExit(f"Missing {exc.name}. Install scripts/requirements.txt in this Python environment.") from exc


def main():
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        sr = 48000
        t = np.arange(sr // 2) / sr
        beat = np.exp(-t * 15) * (np.sin(2*np.pi*130.81*t) + .4*np.sin(2*np.pi*392*t))
        audio = np.tile(np.round(beat * 14000).astype("<i2"), 32)
        source = root / "test.wav"
        with wave.open(str(source), "wb") as f:
            f.setparams((1, 2, sr, 0, "NONE", "NONE"))
            f.writeframes(audio.tobytes())
        dest = root / "prepared"
        with redirect_stdout(io.StringIO()):
            run(source, dest, 120, 0)
        info = json.loads((dest / "Intake.json").read_text())
        tempo_ok = any(abs(v - 120) < 1 for v in info["bpm_candidates"])
        with wave.open(str(dest / "Checks/Reference.wav"), "rb") as f:
            audio_ok = (f.getnchannels(), f.getframerate(), f.getnframes()) == (2, sr, len(audio))
        midi = mido.MidiFile(dest / "Grid draft.mid")
        if not (audio_ok and tempo_ok and abs(midi.length - 16) < .001):
            raise SystemExit("Check reference duration, pulse detection and MIDI grid.")
        part = mido.MidiFile(type=0, ticks_per_beat=96)
        part.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo",tempo=500000),
            mido.Message("note_on",note=48), mido.Message("note_off",note=48,time=48)]))
        part.save(root / "bass.mid")
        prepare(root / "bass.mid",dest / "Intake.json",dest / "Grid draft.mid",root / "aligned.mid")
        aligned = mido.MidiFile(root / "aligned.mid")
        if len(aligned.tracks) != 2 or abs(aligned.length - 16) > .001:
            raise SystemExit("MIDI alignment failed.")
        player = root / "comparison.html"
        make([dest / "Checks/Reference.wav"]*3, ["Original","Mix","Clés 音"],120,[1,5],player)
        if "Clés 音" not in player.read_text(encoding="utf-8"):
            raise SystemExit("Player encoding check failed.")
        if not check_lengths(root / "bass.mid"):
            raise SystemExit("Unexpected note duration.")
    print("PASS | 120 BPM | 8 bars | stereo WAV and MIDI verified | no FL connection tested")


if __name__ == "__main__":
    main()
