# Build and check a chorus

1. Mark the downbeat and next section on the aligned full mix. For 4/4 use 4 × bars × 60 / BPM seconds. A source session can include a count-in missing from the aligned stems. Measure the offset separately for each source, then verify a late transient. Trim to the same frame count. Preserve pickup notes and compare both halves for fills, held notes and rests.
2. Carry forward the confirmed FPC kit and Serum bass on a separate project copy. Render the complete new MIDI phrase. Test chord tones at original velocity and voicing. Preserve both VST3 state and an aligned dry or processed print with a clear label. Recheck a fresh instance by ear if the host shows defaults.
3. For an immediate PAT audition put the entire hook in Pattern 1. Use separate single-channel patterns in SONG, one clip per lane. Never sequence the audition pattern over these clips. Keep FPC pitches together. For sample triggers check root note, velocity, sample start, stretch, loop points and note tails. Leave the comparison audio outside the arrangement.
4. For generated 26.2.3 starter copies with 96 PPQ, continuous channel indices, sequential single-channel patterns starting at 2 and one 88-byte clip each in that order, run the following local check before opening. Other layouts need their own verification.

       python scripts/check_chorus.py chorus.flp --bars 8 --bpm 116

   This checks note equality, clip positions, tempo and sampler paths. Check internal FPC paths separately. These layout assumptions are experimental. Verify PAT and SONG playback at low volume, solo each instrument, compare a native bounce to the preview, then reopen from a copy. If recall fails, mute the affected instrument and place its print at bar 1. Record user playback confirmations separately for each phase.

## Playback evidence

The user confirmed both Pattern 1 and SONG playback on the eight-bar, ten-channel FL Studio 26.2.3 build with FPC, two Serum instances and seven sampler channels. This establishes the short layout on that installation. It does not establish parameter identity, long-sample seeking or portability. See [full arrangements](full-song.md) before expanding.
