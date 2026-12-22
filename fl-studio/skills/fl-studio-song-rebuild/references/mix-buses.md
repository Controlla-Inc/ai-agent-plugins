# Three group faders

**Audio length correction for FL 26.2.3**  Earlier playback or mute confirmations did not verify full-length audio lanes. A screenshot showed seven tiny clips at the start despite full WAVs in the picker. The previous builder incorrectly used a beat count as the source end. For complete recordings keep the Playlist duration in ticks and write float32 -1.0 to both source offsets at bytes 24 and 28 of each 88-byte audio record. Do not rewrite pattern offsets. Rebuild from the paired source with the corrected playlist_copy.py. Verify waveform coverage and listen to vocals and backing parts at early and late markers. This fix passed binary checks and awaits native playback confirmation.

Use a fresh filename next to the source project. This helper is specific to the original 26.2.3 ten-part paired starter expanded to twelve channels using drum_bus.py. It expects the unused Reverb and Delay inserts to be empty and the drum bus already working. Do not apply it to a modified mix with sends or effects.

    python scripts/mix_buses.py drum-bus.flp grouped.flp

Insert 14 receives lead and backing vocals from 2 and 9. Insert 15 receives bass, chords, pad and keys from 6, 7, 10 and 11. Insert 16 keeps the six rhythm sources. Each group goes directly to Master. Confirm only the six new source sends and two bus names change. The helper adds no processing. These dry groups use the same roles as the aligned pre-master prints.

## Faster repeat builds

With Python and mido, use the command below once the approved paired full-song project, media files and marker MIDI are prepared. Supply actual bar count including pickup and tail, and the real tempo. The example uses 4/4.

    python scripts/finish_mix.py paired.flp markers.mid grouped.flp --bars 87 --bpm 116

The source must pass check_chorus.py with the expected single-pattern audition and ten single-channel patterns. The marker file needs a marker at tick zero and separate named section starts. Refer to sections.md for boundary cases. This runs Playlist conversion, section editing, three-pad splitting, separate mixer routing and all three buses. It does not generate stems, perform transcription or select synth patches. For changed layouts or alternate pad maps use the individual stages and check the source assumptions. Keep all original media beside the project.

A repeat build reproduced the staged output byte for byte on the test project. The first listener reported hearing drums and chords but missing vocals and other instruments. Treat the three-bus version as experimental. A matching file build and unmuted Channel Rack cannot establish audible Mixer or Playlist output. Keep the confirmed drum-bus version as the fallback. Check SONG mode, Playlist mutes and source/return meters before relying on this layout. In SONG, mute each group separately and restore it before the next test. Muting 14 should leave the instrumental. Muting 15 should leave drums and vocals. Muting 16 should leave music and vocals. Check relative level and missing sends after restoring all three.
