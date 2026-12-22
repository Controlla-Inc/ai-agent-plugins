# Serum matching and recall

For a new sound, audition the original mix and a separated stem. Choose the same phrase, check actual transients and pitch against any existing MIDI, and distinguish source offset from musical timing. A prewritten bass part can contain fills during rests. Listen for octave jumps, syncopation, glides and tails. Preserve a pickup while keeping the loop within its bar count.

## Isolated test

Use an installed and licensed Serum 2 VST3. A separate host keeps the live project intact. The tested environment used Python 3.12, pedalboard 0.9.26, numpy and mido. Choose plugin_name='Serum 2' explicitly because the bundle also exposes Serum 2 FX. For the isolated baseline start at Init. Compare with shortlisted patches loaded in Serum itself. Use the same rate, buffer size, MIDI and warm-up procedure throughout. Reacquire parameters by exact unique name after warming up or resetting. A cached array position previously pointed to an unrelated LFO or MIDI CC after initialization. The host exposed over 2,600 controls while the initial FL MCP query returned only 100. Never transfer numeric indices between these environments.

Create a JSON object mapping exact control names to normalized numbers between 0 and 1. Use a single part, with its embedded tempo, under one minute. From the skill folder run

    python scripts/serum_render.py /Library/Audio/Plug-Ins/VST3/Serum2.vst3 part.mid controls.json new-take

This writes an Init state, a host preset, fresh-instance audio and a comparison of requested, applied and recalled values. The helper uses a version-specific parameter interface. Check for missing controls and silent audio before judging results. Name and archive the winning settings separately from the analysis.

For a warm bass, a tested starting point was the default saw with phase randomness off, sine sub level 9%, MG Low 18 around 135 Hz, resonance 54%, drive 21%, amplitude attack 21 ms and release 59 ms. Fit the material. Compare alternate cutoffs, resonance, drive and envelope times on identical notes. Match levels, listen to sparse and full passages and compare short-time spectra and the amplitude envelope against a dry Init baseline. Check especially the high notes and transitions. Treat measured distance as a ranking aid. It is not a perceptual match percentage.

## Verify three different outcomes

1. Compare the sound immediately after editing to a fresh instance rendered from the saved VST3 preset. The helper reports a relative spectral difference, with zero meaning identical magnitude spectra for that comparison.
2. Compare individual controls too. On Serum 2.1.4, a test rendered almost the same sound after recall while the external host reported defaults for ten edited parameters. Inspect the FL editor and reapply from the named recipe if necessary. Preserve the comparison even when audio matches.
3. Test Pattern playback in FL Studio. A host .vst3preset is distinct from a Serum browser .SerumPreset. Only claim native preset recall after saving inside Serum and reopening it on a fresh instrument. Document the exact host and instrument version.

## Optional FLP experiment

For a copy of the exact FL Studio 26.2.3 Song Rebuild starter, channel index 2 is the first Serum instance. The following helper checks that both Init chunks match byte for byte, embeds the two new VST3 state chunks and writes four bars or less of type 0, 96 PPQ MIDI into Pattern 1. It refuses incompatible starters and pre-existing output files. The Playlist remains empty. Use the session's real whole-number BPM.

    python scripts/serum_pattern.py starter.flp new-take/Init.vst3preset new-take/Patch.vst3preset part.mid separate-test.flp --bpm 116

Structural checks passed on a nine-note test. The user confirmed bass playback in FL Studio. Exact parameter recall remains unverified. Use the normal FL Studio instrument, MIDI import and Save As workflow if the wrapper differs. Keep experimental files local until tested for working paths and plugin recall.
