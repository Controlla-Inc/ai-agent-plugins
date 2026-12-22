# Project delivery and seeking

**Audio length correction for FL 26.2.3**  Earlier playback or mute confirmations did not verify full-length audio lanes. A screenshot showed seven tiny clips at the start despite full WAVs in the picker. The previous builder incorrectly used a beat count as the source end. For complete recordings keep the Playlist duration in ticks and write float32 -1.0 to both source offsets at bytes 24 and 28 of each 88-byte audio record. Do not rewrite pattern offsets. Rebuild from the paired source with the corrected playlist_copy.py. Verify waveform coverage and listen to vocals and backing parts at early and late markers. This fix passed binary checks and awaits native playback confirmation.

Keep a copy of the user-confirmed layout. For seeking, place full-length recordings as Audio Clips at the same origin. Remove the matching sampler triggers. Leave live drums and synths as individual patterns. Make a second version with aligned prints replacing all plugin instruments. Check clip lengths, mixer routes, note equality and absence of reference audio. Keep the listening master outside both arrangements.

## Experimental helper

For the exact paired 26.2.3 ten-channel layout with one complete region per lane, use the following on a working copy with its project-local samples. Requires Python and mido. The helper checks channel order, routes and WAV duration, writes only new files and does not relocate media. The printed option expects FPC.wav, Bass.wav and Palm.wav beside the project. Verify these are the correct unmastered full-length renders before running.

    python scripts/playlist_copy.py paired.flp playlist.flp --bars 87 --bpm 116
    python scripts/playlist_copy.py paired.flp audio.flp --bars 87 --bpm 116 --printed

Substitute the real bar count including pickup and tail. The helper uses channel indices for audio clip references and pattern IDs above the pattern base for live parts. The mixed layout has three patterns and seven audio clips. The printed layout has ten audio clips. Both start in SONG. The previous Pattern 1 audition remains only in the paired project.

The user confirmed mixed-layout playback from bars 23 and 75 in FL Studio 26.2.3. This covers the seven audio clips plus three live pattern layout on the original Mac. The ten-print version and moved-folder recall remain unconfirmed. Test the opening, a later downbeat with vocals and the ending in FL. Check missing samples, root pitch, time stretch and drum levels. If conversion fails, retain the confirmed paired version and import aligned WAVs in a blank project at the original tempo.

Include routing notes, individual MIDI, labeled prints, plugin requirements, patch settings and separate listening masters. Test archive integrity and verify extracted contents. Absolute paths can silently resolve to earlier files. Confirm a moved copy without the original paths available before claiming portability.

## Native masters and exports (Phase 32)

The listener confirmed playback of the new bass in the first verse and both hooks. That approval covers those positions on the existing system. Preserve the approved project. Compare the actual FL output with the reference before deciding how much gain, width or EQ to apply. An earlier offline preview and native FL render differed in loudness by about 3 LU.

For a Mac with the verified FL Studio 26.2.3 build, use [Image-Line’s batch rendering instructions](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/fformats_save_export.htm) with a dedicated folder containing only the intended FLP copies, complete audio paths and a fresh output folder. This command uses the installed application name and two absolute folder paths.

    open -ng "/Applications/FL Studio 2026.app" --args -R -Ewav "-F$input/" "-O$output/"

Track any extra instance separately. Leave the user's current session and playback alone. Check file completion, PCM format, duration, nonzero audio, peak levels and section markers. A running app can remain after a completed batch. Close only confirmed temporary render instances. Check the original connection afterwards. Do not assume sample rate or bit depth from the project media. A test with 48 kHz source material rendered at 44.1 kHz, 16-bit. If higher source precision is essential, use FL's export dialog and verify the actual WAV.

- For the tested exclusive three-bus layout, render separate copies with other group faders at zero. Retain the upstream kick and silent sidechain paths. Verify group names, graph and all non-target records before rendering.
- Check the complete file and short windows. Repeated passes can vary by section. Compare isolated hits against the mix using cross-correlation, check pitched passages for ambiguous lag peaks, and adjust only demonstrated offsets across silence. One test required a seven-sample adjustment for part of the opening. Never bake that value into future jobs. Check the instrumental in solo for residual lyrics or percussion. If deriving a remaining stem by subtraction, label it, audition it and compare it to the isolated render. A perfect sum alone cannot prove clean separation.
- For aligned stereo integer WAVs, use scripts/check_render_sum.py mix.wav drums.wav music.wav vocals.wav. By default this demands an exact null. On a native re-render across bit depths, use a measured residual limit such as --tolerance-dbfs -90 after reviewing the file. Allow extra trailing frames only after verifying length and silence with --max-silent-tail N. Test the playback project from its first sample. Calibrate gain against the source audio in that actual template. A raw channel volume of 12800 produced considerable gain on copied audio clips. No fixed value is universal.
- Work at floating point precision. Match section dynamics, compare mono and stereo, listen through the tail and verify loudness, range and true peak on the final WAV and decoded lossy copy. Use the same transfer settings for the aligned instrumental when preserving mix balance. A 24-bit output after processing a 16-bit render does not recover lost source detail.
- Deliver the stereo master, instrumental, aligned unmastered stems and the editable project separately. Document any external master processing, automation, required plugins and source precision. Confirm the archive integrity and reserve portability claims for a moved-folder test with original paths unavailable.
