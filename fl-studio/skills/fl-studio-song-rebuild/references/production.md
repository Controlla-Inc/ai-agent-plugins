# Template and sound design

Use a clean Empty template with a clear Master. Check for stray effects. Save the previous session before switching. The included [starter project](setup.md#starter-project) already has this done. Otherwise an existing Song Rebuild template is faster if the routing still matches. Leave the default project preference unchanged.

1. Use the blank Sampler for percussion, add FPC, then add two Serum 2 VST3 instances. The tested global order was Sampler 0, FPC 1, Serum 2 at 2 and 3. Prefer Add → FPC and Add → Serum 2. If Serum is installed but missing from Add, verify its VST3 entry in the Plugin database. On this Mac a copy of Installed/Generators/VST3/Serum 2.fst in Generators/Synth special made it available immediately. Preserve existing favourites. Avoid the FX variant.
2. Read assets/template-layout.json. Each row contains Playlist and Mixer number, channel index, name and integer colour. Minus one reserves a label and leaves routing alone. On a blank working copy replace the second element of rows 3, 4, 6 and 7 with the verified indices for FPC, Sampler, Bass and Chords respectively. Pass the complete rows to fl_layout. Check the returned Playlist and Mixer names, then re-read channel routing via fl_state. It assigns colours and routing. It does not insert effects or create linked Instrument Tracks. For native linking, drop a generator on the Playlist header or use Track mode → Instrument track → Use existing.
3. The other lanes reserve space for reference, vocals, sub, pluck, lead, pads, keys, guitar, FX and three returns. Add instruments or sends when the reference needs them. Numbers 14–16 have no processing until configured. Keep factory FPC pads out of the final rebuild.
4. File → Save as template. Type the actual name and check the resulting file. Pasting once produced just the letter v. FL switches to the newly saved template. Save a separate working copy before adding notes. Check the project name and path because a focused mixer can open a mixer preset save dialog.

## Controls and A/B

Read fl_parameters by global channel. Reconfirm the intended plugin and exact parameter name. With playback stopped, record the original value before a test. Call fl_serum(channel, param, expected, value) with the observed name and a normalized value from 0 to 1. Read back through fl_parameters after settling. Restore tests in a finally block and read back again. Serum 2 Init exposed A Level at index 21. It changed from 0.75 to 0.60 and back in an independent read. Re-discover indices on other systems. Templates can rename channels, so identify them by role and plugin. Some stepped parameters snap. Exposure beyond the first 100, matrix editing and native preset saving need separate checks.

Start with envelopes and oscillator character, then filter, pitch movement, unison, stereo width, modulation and FX. Compare the same short MIDI phrase against the original at matched level. Save the patch in Serum, embed eligible custom content and reload on a new instance. [Xfer embedding guidance](https://xferrecords.com/web-manual/serum-2/embedding-content-when-saving-a-preset).

## Mac shortcuts by focus

| Focus | Keys | Result |
|---|---|---|
| Main | F5 through F9 | Playlist, Rack, Piano Roll, picker, Mixer |
| Channel Rack | Cmd L | Assign free Mixer inserts |
| Mixer | Shift Cmd L | Assign consecutive inserts |
| Piano Roll | Cmd M | Import MIDI |
| Playlist or Piano Roll | Cmd B | Repeat the selection to the right |
| Playlist | Shift Cmd V | Make selected clips unique |
| Playlist | Option T | Add marker |
| Main | Cmd N / Cmd R | Save new version / WAV export |

Check focus. Cmd B can toggle Blend Notes outside the editors. Duplicate exact bar ranges and make variations unique. Split by channel separates instrument channels, leaving FPC pitches together. Prefer whole performances for changing parts. [Shortcuts](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/basics_shortcuts.htm), [Playlist](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/playlist.htm), [producer templates](https://www.reddit.com/r/FL_Studio/comments/ufcxln/) and [linear workflows](https://www.reddit.com/r/FL_Studio/comments/1fs76o6/).
