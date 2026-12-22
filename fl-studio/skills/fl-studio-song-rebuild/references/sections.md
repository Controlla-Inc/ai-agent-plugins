# Independent sections in the Playlist

**Audio length correction for FL 26.2.3**  Earlier playback or mute confirmations did not verify full-length audio lanes. A screenshot showed seven tiny clips at the start despite full WAVs in the picker. The previous builder incorrectly used a beat count as the source end. For complete recordings keep the Playlist duration in ticks and write float32 -1.0 to both source offsets at bytes 24 and 28 of each 88-byte audio record. Do not rewrite pattern offsets. Rebuild from the paired source with the corrected playlist_copy.py. Verify waveform coverage and listen to vocals and backing parts at early and late markers. This fix passed binary checks and awaits native playback confirmation.

Keep the confirmed mixed Playlist as a fallback. In FL Studio use View > Playlist and choose SONG on the transport. Check at least two starts well inside the arrangement. For a transition test, start one bar before the section to catch pickups.

The experimental section_copy.py helper accepts the unmarked mixed output of playlist_copy.py on FL Studio 26.2.3 with 96 PPQ and three live patterns in drum, bass and chord order. Supply a fixed-tempo 4/4 MIDI file with distinct named marker events starting at tick zero. Place the destination beside the source. Use a fresh filename.

    python scripts/section_copy.py playlist.flp arrangement.mid sections.flp

Each nonempty instrument section gets an independent pattern. Continuous audio stays intact to avoid cuts in vocals and effects. A marker-crossing attack up to four ticks early moves that instrument clip edge earlier. Preserve that offset when moving clips. If a longer note crosses a boundary, keep the continuous version or choose another boundary.

The helper reconstructs absolute note events from the generated clips and checks them against the original including duration, pitch and velocity. For delivery also check audio records byte for byte, lane assignments, unique clip IDs, absence of overlaps, local paths and FPC layers. List section starts and pattern numbers. Structural validation cannot confirm FL playback. Check labels, timing through boundaries and playback after seeking before recommending the sectioned version as a default.

## Playback confirmation

The user confirmed normal playback and visible Playlist section names in the sectioned mixed project on FL Studio 26.2.3. Keep this layout as the fallback before separating FPC pitches. See [separate drum lanes](drum-lanes.md).
