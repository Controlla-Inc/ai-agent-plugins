# Independent FPC Playlist lanes

**Audio length correction for FL 26.2.3**  Earlier playback or mute confirmations did not verify full-length audio lanes. A screenshot showed seven tiny clips at the start despite full WAVs in the picker. The previous builder incorrectly used a beat count as the source end. For complete recordings keep the Playlist duration in ticks and write float32 -1.0 to both source offsets at bytes 24 and 28 of each 88-byte audio record. Do not rewrite pattern offsets. Rebuild from the paired source with the corrected playlist_copy.py. Verify waveform coverage and listen to vocals and backing parts at early and late markers. This fix passed binary checks and awaits native playback confirmation.

Use scripts/split_drums.py on the exact unmodified section_copy.py output for FL Studio 26.2.3 with the three-pad kit. Preserve a fallback. Use a new filename in the same directory.

    python scripts/split_drums.py sections.flp separate-drums.flp

This helper expects channel index 1 to be FPC, drum patterns on Playlist lane 3, unused lanes 12 and 13 and single-use section patterns. It places MIDI notes 36, 38 and 42 on Playlist lanes 3, 4 and 5 and moves the two displaced clips with their labels to 12 and 13. Bass and chord pattern numbers stay unchanged. Empty pad sections remain empty. Check early attacks and compare absolute notes, markers, samples, plugin states and clip IDs. The helper rejects other drum pitches.

Use the Playlist lane switches in SONG to audition individual drums. All three patterns address the same FPC and mixer insert. Channel Rack or insert mute silences the kit. Separate mixer processing requires pad output routing or separate audio prints. For audio edits, mute the corresponding live lane before adding the aligned print.

Export individual MIDI from absolute note positions, preserving PPQ, tempo, velocity and end time. Render from the same pre-quantization sources and gain settings as the approved kit. Sum aligned PCM at unity in a wide accumulator and compare against the approved print. Check any difference before applying small rounding corrections. Re-read delivered WAVs to verify the sum. Sample-based previews do not verify live FPC playback.

Structural and export checks passed on the three-pad fixture. The user confirmed playback and independent kick, snare and closed-hat Playlist mutes in FL Studio 26.2.3. This confirms lane isolation with a shared FPC insert. For independent faders see [drum mixer routing](drum-mixer.md).
