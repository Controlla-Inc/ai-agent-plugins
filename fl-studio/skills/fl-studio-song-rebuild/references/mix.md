# Reference matching after playback confirmation

Use a separate project copy. Retain the original notes, clip positions, patch states and source audio. Check every new sample path, including FPC layers. Use distinct sample names across versions when using shared search paths.

Measure the whole reference, previous render and revision in order. The helper needs FFmpeg.

    python scripts/measure_mix.py reference.wav previous.wav revision.wav

Positive LU differences mean louder than the first file. Evaluate integrated loudness, loudness range and true peak separately. Compare complete versions of the same performance. Use a common pickup offset for short A/B excerpts. Match each pair by ear after level matching, leave a short gap and document the order. A close LUFS match alone says little about tone or groove.

Check voice against kick and bass, chord attack, stereo spread, sparse breakdowns and the final drop. Inspect mid and side energy and listen in mono. Use restrained changes and remeasure the actual delivery files. Keep instrumental and vocal versions on the same timeline. Keep the reference and A/B excerpts outside the active arrangement.

List which changes live in the FLP, which are printed into samples and which require external master processing. Do not report listening-master readings as native FL measurements. Verify a native render separately if available. Recheck the project layout, archive contents, plugin recall and portability before claiming them.

The user confirmed playback of the revised full-song mix in FL Studio 26.2.3. Preserve that version before converting long sample triggers to Playlist audio. This confirmation covers playback only.

## From a confirmed five-Serum arrangement to a mix revision

The listener confirmed full playback of the 94-bar Phase 19 arrangement. That confirmation applies to the arrangement before mix automation. Keep the confirmed version available for comparison.

- Compare the aligned listening copy and the prior full preview at identical bars. Check low end, mid and side energy, kick recovery, transitions and the last audible tail. A louder stereo file can conceal a weak hook. Inspect the mid signal separately.
- Save edited Serum states only after processing a short note passage. In this host saving immediately returned byte-identical Init states even though the editor reported the changes. Reject unintended Init matches. Render the same probe after loading the saved state into a fresh host. Compare levels, spectral balance and stereo difference before printing the full part. Check for probe leakage before the first note.
- Preserve MIDI and clips. For simple section patterns in this FL 26.2.3 layout, store channel volume events with their own pattern before the notes. Use relative 96 PPQ ticks, start each pattern with an explicit level and end inside its actual clip. Duck from actual kick attacks. Avoid rewriting existing automation. In FL test seeking, kick recovery and the fade independently.
- Print vocal rides and effects into separate aligned WAV copies. Keep the slice windows clear, including delay tails. Preserve FPC paths at their original encoded widths. Compare channel plus pad mappings with the source and verify all active velocity layers. Retain dry media outside the revised project.
- Run scripts/check_mix_revision.py previous.flp revision.flp for a compatible 12-channel project with one clip per pattern. It checks structural continuity, automation bounds and local WAV links. Check the actual pad mapping separately. A native bounce and moved-folder test remain independent of the offline render and archive checks.

## Drum timing and instrument thickness after mix playback

The listener confirmed Mix 02 playback at bars 30, 54, 70 and 86 in FL 26.2.3, then reported weak drums and intermittent timing slips. Playback alone does not confirm the timing or balance.

- Compare attacks in the combined drum stem and the isolated kit against the grid in multiple sections. A kick waveform can peak tens of milliseconds after the high-frequency attack. Measure sample leading silence too. Estimate the shared offset from repeated sharp attacks. This test had an offset around +24 ms, or five ticks at 96 PPQ and 130 BPM. Measure each new song independently.
- Check low velocity runs alongside note offsets. An early transcription window may miss the attack and assign minimum velocity to a whole phrase. Scan for empty MIDI bars over strong isolated drums. Restore only supported hits and retain rests, rolls and triplets. Check for double hats and repeated attacks across section edges.
- Rebuild the pattern clips, MIDI backups and kick-driven synth automation from the corrected hits. Compare non-drum absolute notes and all routes to the approved mix. Validate the new pre-effects rack first. Adding a mixer effect increases the plugin count, so the fixed ten-plugin helper applies before insertion. Verify that removing the new slot block restores every pre-effects event and that the slot is enabled on the intended bus.
- For thickness, audition a second oscillator at low level. Try a stable upper harmonic on bass, fine detune on chords and a lower octave under a high lead. Rebalance each layer and check fresh-host preset recall. Use equal integrated loudness when comparing revisions, and check drum levels separately in busy and sparse sections. Keep offline compressor estimates distinct from native playback evidence.

## Full mix after the chord correction (Phase 31)

The listener confirmed playback of the corrected verse, lift and first hook across five positions in the prior Chops project. Keep a copy. When the notes and groove have approval, start by comparing levels, stereo image and tone across sections.

Use NumPy and SciPy with aligned, equal-duration stereo PCM16 WAVs at the same rate. Substitute the song tempo and first bar of each section, including the opening. Each span ends at the next start or end of file.

    python scripts/balance_report.py reference.wav previous.wav revision.wav --bpm 130 --starts 1 10 18 22 30 46 58 70 86 92 --out balance.csv

The first file is the reference. Measured rows describe each file. Delta rows subtract the corresponding reference section. RMS is stereo level in dBFS, S/M compares side and mid energy, and MonoFold is the level change on averaging left and right. The other columns are shares of total spectral power in dB. Band edges in Hz are 0, 100, 250, 700, 2200, 5500, 10000 and Nyquist. Disregard silent windows. Check the continuous song by ear and use measure_mix.py separately for LUFS and true peak. Use reference_sections.py for fast level-matched listening. A level-matched player hides the relative loudness of adjacent sections.

- If a verse feels small, audition the lead and bass together. Compare the side signal and mono fold. Try modest high-passed side gain or short quiet opposite-polarity reflection taps on the voice and check the mono lead and slice gaps. Keep source copies. Test the same section in the second verse before reusing a move.
- Find the contributor to a dense hook by listening to groups. For a congested chord bounce try a broad, gentle cut near 450 Hz. Check the stabs against the vocal, the kick recovery and the full hook. Treat pre-duck and already ducked versions separately and preserve fades. Listen through a transition before committing.
- On the tested FL 26.2.3 pattern layout, resolve channel names separately for every edition. Adjust only scheduled channel level events. Keep the event tick, controller, channel, note, clip, mixer and plugin records intact apart from verified media path changes. Scale the existing gain curve without moving the ducking or replacing automation. Confirm note times, velocity layers, sample lengths and zero cut edges. Recheck sidechain response if the key source, level or route changes.
- Record edits to native automation separately from printed source processing. Compare aligned full and instrumental files, and reserve claims about native sound and project portability for actual FL playback tests.
