# Editable instruments

Find the exact score, sound source and preset for each non-vocal lane. Match the host plugin class ID to the preset, verify the installed path and audition the preset with the actual part. A vendor preset name can differ from the working track label. A separate host test cannot establish native FL recall. Preserve effect settings or state which effects were printed only. For a missing instrument supply a clearly labeled playable sampler option.

For percussion, recover the original one-shots, tuning, trims and balance. Assign one pad per note, including all pitches of a log drum. Verify each pad's MIDI number and velocity layers. Preserve the original notes, microtiming and dynamics across section boundaries. Check unneeded pad mappings for conflicts. Keep each instrument on its existing mixer route.

Replace the old audio clip when adding the corresponding MIDI. Keep the audio backup outside the active arrangement. Reconstruct absolute events from the pattern clips and compare with source MIDI. For the 12-channel 96 PPQ layout with replacement parts Rim, Shaker, Log, Haze and Felt, run the following on each version.

    python scripts/check_live_parts.py project.flp MIDI

The initial structural test covered five additional instruments and two remaining vocal clips. Both keyboard presets produced audio in a separate VST3 host. The user confirmed that the live-instrument version plays correctly in FL Studio 26.2.3. Exact control readback, individual levels and bus isolation remain separate checks. See [reusable live arrangements](live-arrange.md). Single-note sampler fallbacks can change timbre and note length across the keyboard.
