"""Audition an Init-based named-control recipe and test VST3 recall in an isolated host."""

from pathlib import Path
import argparse, json, wave
import numpy as np
import mido
import pedalboard


def run(plugin, midi, recipe, dest):
    dest.mkdir(parents=True, exist_ok=False)
    sr = 48000
    t = 0
    ev = []
    for msg in mido.MidiFile(midi):
        t += msg.time
        if msg.type in ("note_on", "note_off"):
            ev.append((bytes(msg.bytes()), t))
    if not ev or t > 60:
        raise ValueError("Choose a short isolated MIDI part under a minute")

    def load():
        return pedalboard.load_plugin(str(plugin), plugin_name="Serum 2")

    def play(v):
        return v(
            ev,
            duration=t + 0.5,
            sample_rate=sr,
            num_channels=2,
            reset=False,
            buffer_size=512,
        )

    v = load()
    (dest / "Init.vst3preset").write_bytes(v.preset_data)
    v([], duration=0.1, sample_rate=sr, num_channels=2, reset=False, buffer_size=512)
    byname = json.loads(recipe.read_text(encoding='utf-8-sig'))

    def lookup(v):
        groups = {}
        for p in v._parameters:
            if p.name in byname:
                groups.setdefault(p.name, []).append(p)
        if any(len(groups.get(n, [])) != 1 for n in byname):
            raise ValueError("Missing or ambiguous parameter")
        return {n: g[0] for n, g in groups.items()}

    params = lookup(v)
    for name, value in byname.items():
        if not 0 <= value <= 1 or params[name].name != name:
            raise ValueError(name)
        params[name].raw_value = value
    a = play(v)
    if any(params[n].name != n for n in byname):
        raise ValueError("Plugin reindexed its parameters")
    preset = v.preset_data
    (dest / "Patch.vst3preset").write_bytes(preset)
    w = load()
    w.preset_data = preset
    b = play(w)
    if not np.isfinite(b).all() or np.std(b) < 1e-6:
        raise ValueError("Invalid recall audio")

    def spectrum(z):
        u = z.mean(0)
        return abs(
            np.fft.rfft(u[: len(u) // 2048 * 2048].reshape(-1, 2048) * np.hanning(2048))
        )

    s = spectrum(a)
    error = float(np.linalg.norm(s - spectrum(b)) / max(np.linalg.norm(s), 1e-12))
    recalled = lookup(w)
    report = dict(
        relative_spectral_error=error,
        values={
            n: dict(
                requested=value,
                applied=params[n].raw_value,
                recalled=recalled[n].raw_value,
            )
            for n, value in byname.items()
        },
    )
    (dest / "Recall.json").write_text(json.dumps(report, indent=2))
    with wave.open(str(dest / "Recall.wav"), "wb") as f:
        f.setparams((2, 2, sr, 0, "NONE", ""))
        f.writeframes((b.T / max(1, abs(b).max()) * 26000).astype("<i2").tobytes())
    print(
        "Relative spectral error",
        error,
        "Readback discrepancies",
        sum(
            abs(r["recalled"] - r["applied"]) > 0.001 for r in report["values"].values()
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for x in ("plugin", "midi", "recipe", "dest"):
        p.add_argument(x, type=Path)
    run(**vars(p.parse_args()))
