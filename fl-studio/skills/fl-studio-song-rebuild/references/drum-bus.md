# Drum bus and group prints

**Audio length correction for FL 26.2.3**  Earlier playback or mute confirmations did not verify full-length audio lanes. A screenshot showed seven tiny clips at the start despite full WAVs in the picker. The previous builder incorrectly used a beat count as the source end. For complete recordings keep the Playlist duration in ticks and write float32 -1.0 to both source offsets at bytes 24 and 28 of each 88-byte audio record. Do not rewrite pattern offsets. Rebuild from the paired source with the corrected playlist_copy.py. Verify waveform coverage and listen to vocals and backing parts at early and late markers. This fix passed binary checks and awaits native playback confirmation.

Use a separate copy after confirming the individual Mixer mutes. The experimental helper targets the exact FL Studio 26.2.3 drum_mixer.py output. Do not apply to a user mix with modified sends, effects or automation.

    python scripts/drum_bus.py separate-mixer.flp drum-bus.flp

Keep both projects together. This uses the idle Parallel insert 16 as a dry drum bus. Kick, snare, closed hat, shaker, rim and log on 3, 4, 5, 8, 12 and 13 route only to 16. The bus feeds Master. Other instruments retain their paths. Recheck the role of the log drum for other arrangements. If the source differs, use a free Mixer insert and exclusive routes in FL Studio.

Check source levels, send amounts and the absence of simultaneous direct Master routes. Verify that only the intended routing records and bus name change. In SONG mute 16 during a full passage and listen for the rhythm section to drop out while bass, harmony and vocals continue. Restore 16, test one individual mute, then compare balance with the approved version. The user confirmed playback in FL Studio 26.2.3 and that muting insert 16 silenced all drums and percussion. Exact send levels were not measured in FL. Preserve this version before adding [vocal and music buses](mix-buses.md).

## Grouped pre-master WAVs

For this layout use aligned stereo 16-bit PCM source prints and NumPy. Supply a fresh destination.

    python scripts/group_prints.py project-folder new-prints

Rhythm sums FPC, Shaker, Rim and Log. Music sums Bass, Palm, Haze and Felt. Vocals sums lead and bgv. The helper checks formats and headroom, then reads the outputs back to verify the sample sum against the ten sources. Never include both FPC and its separate drum files. Keep the grouped files out of the active project to prevent doubling. These files represent the source prints, not the native bus or mastered mix.
