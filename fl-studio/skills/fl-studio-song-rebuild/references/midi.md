# MIDI and drum verification

Use Python 3.12 with mido and FFmpeg. From the skill root, choose fresh destinations. Keep raw MIDI and an unprocessed mix. Check note counts by track first. Track 0 often holds tempo only.

    python scripts/align_stems.py --input-dir stems --output-dir aligned --sample-rate 48000 --reference mix.wav
    python scripts/prepare_midi.py retime raw.mid timed.mid --bpm 116
    python scripts/prepare_midi.py simplify timed.mid chords.mid --track 1 --max-notes 4
    python scripts/prepare_midi.py drums isolated.mid mapped.mid --map map.json

Use the project rate and measured tempo. Alignment converts to stereo PCM and pads ends. Inspect alignment-audit.json. Equal length alone cannot establish synchronization. Check pickups, start offset and cumulative drift. Retime integrates the original tempo map in seconds before conversion to fixed-tempo ticks. Keep intentional tempo changes when appropriate.

Apply simplification only to a verified harmony track. Compare actual changes and rests against the original stem, hand-correct the result and retain expressive riffs. Keep bass monophonic where musically appropriate. Use empty patterns and target the correct Piano Roll with Cmd M. Check import options, velocity, leading space, length and actual channel. Protect populated patterns from overwrites. For scripted editing use the separate [Piano Roll API](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_scripting_api.htm). The MIDI controller alone does not run a Piano Roll script.

## Regenerated drums

Inventory the actual regenerated files and audition alternatives. Record role, rank, input pitch, pad, output pitch and filename. Prepare isolated MIDI channel 10 (mido channel 9). Example map.json is {"36":36,"38":38,"42":42} for a verified kick, snare and closed hat. Check numeric notes, since octave labels vary. The helper rejects missing pitches. Give toms, rim, percussion and cymbals separate mappings. Report missing sounds instead of silently substituting.

In FPC check the loaded layout and numeric assignments. Clear or replace every active velocity layer, since dropping a sample on one layer may leave the others sounding. Set one-shot playback, choke groups and velocity response. Save a note layout and kit. Test every used pitch at low and high velocities, check sample paths, watch the FPC meter and listen. Preserve groove, rests and dynamics. Mute the drum guide only after the replacement passes. [FPC manual](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/plugins/FPC.htm).

## Experimental four-bar fixture

Only for a copy of the 26.2.3 starter described in production.md, 96 PPQ with the original 28,494-byte FPC state at channel index 1. The test writes a separate FLP and MIDI directly. It does not exercise the FL import dialog. Use the normal workflow above on other layouts. Use a short ASCII destination, an isolated constant-tempo 4/4 CV.mid and one mono or stereo WAV per pitch named with prefixes "36 ", "38 " and "42 ". Choose four bars containing all three pitches. The file uses absolute paths. Keep its folder in place and use FL's own zipped export for portability after verification.

    python scripts/fpc_test.py "assets/Basic layout.flp" kit test --first-bar 11 --bpm 116

The script checks events and pad IDs, substitutes the same hit across the original 5 kick, 4 snare and 3 hat layers and writes notes into Pattern 1. Other pads retain their original sounds. This is a diagnostic fixture, never a finished kit. Check actual FPC note layout on opening. Select PAT and Pattern 1. Compare the note count, timing, meter and bounce to the prepared MIDI. A separate sample preview cannot prove native playback. If any discrepancy occurs, return to the original clean template and use FL's native loading and MIDI import controls.

## Optional Piano Roll import

Run `python scripts/piano_roll.py mapped.mid Part.pyscript --track 1` with the verified zero-based track index. This embeds just timing, length, velocity and pitch. No runtime MIDI library or external file reads are needed inside FL. Use the same tempo map as the MIDI. Place the generated file in the FL user data folder under Settings/Piano roll scripts. Open an empty pattern on the correct instrument, select the script through the Piano Roll scripting menu and review the result. Existing notes trigger a guard. Verify actual imported notes and playback. The generator was tested with a simulated score. Use Cmd M for native MIDI import when needed.
For humanized loops inspect hits on both sides of each boundary. Use --pickup-ticks with the measured lead in source PPQ ticks to shift both edges earlier. Check the last note ends by tick 1536 at 96 PPQ. This applies to the isolated fixture only. Keep full-song origins unchanged.

### Playback evidence

A user confirmed Pattern 1 played in FL Studio on the four-bar 116 BPM fixture with 47 notes across pitches 36, 38 and 42. File inspection found five kick, four snare and three closed-hat layer references to the selected samples. This establishes basic playback for that starter. It does not verify every layer by ear or establish compatibility with other builds. Preserve the original kit and template.
