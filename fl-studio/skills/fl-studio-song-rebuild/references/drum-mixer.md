# Separate drum mixer inserts

**Audio length correction for FL 26.2.3**  Earlier playback or mute confirmations did not verify full-length audio lanes. A screenshot showed seven tiny clips at the start despite full WAVs in the picker. The previous builder incorrectly used a beat count as the source end. For complete recordings keep the Playlist duration in ticks and write float32 -1.0 to both source offsets at bytes 24 and 28 of each 88-byte audio record. Do not rewrite pattern offsets. Rebuild from the paired source with the corrected playlist_copy.py. Verify waveform coverage and listen to vocals and backing parts at early and late markers. This fix passed binary checks and awaits native playback confirmation.

Use this after independent Playlist mutes work and separate gain, panning or effects are wanted. Preserve the approved shared kit. Use a fresh destination beside the source.

    python scripts/drum_mixer.py split-drums.flp drum-mixer.flp

This experimental helper targets the exact FL Studio 26.2.3 split_drums.py output with the unchanged starter mixer. Avoid using on a hand-mixed project. It does not migrate insert effects, sends or automation. It copies the original FPC state into two additional channels, assigns independent cut groups and changes only the destination channel of existing snare and hat notes. The three instances retain the full kit. Keep each part on its designated pitch. Copies consume extra resources and pad edits are local to each instance. Cross-instance choking will not work for kits that depend on it.

Playlist lanes match the new mixer inserts. The kick uses 3, snare 4 and closed hat 5. Rim and log move to 12 and 13. Check each of these mixer levels, pan settings and master sends before listening. Verify all active sample paths in all FPC states. Confirm every clip and note routes to the matching lane, then reverse the channel remap in memory and compare all absolute note records. Preserve Serum states, timing and section markers.

Test in SONG during a dense passage. Watch three separate meters. Mute one insert at a time, restore it, then compare the complete balance with the approved project. Use the Mixer controls for this test. A Playlist mute alone does not prove mixer isolation. Structural checks passed on the initial build. The user confirmed playback and independent kick, snare and closed-hat Mixer mutes in FL Studio 26.2.3. Meter readings were not reported. Keep this version before adding a [drum bus](drum-bus.md).
