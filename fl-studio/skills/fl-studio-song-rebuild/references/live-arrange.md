# Reuse a verified live instrument rack

For a new song on the included starter use the [song project builder](song-project.md). This page covers a personal rack with its own sounds.

The user confirmed playback of the full editable instrument project in FL Studio 26.2.3. This evidence covers the live version. Individual preset values, the sampler alternative, and all three bus mute tests were not independently confirmed. Keep the working project intact.

Use scripts/live_arrange.py with Python and mido on this exact 12-channel, ten-instrument, two-vocal layout. It preserves installed instrument states, drum samples, insert assignments and buses. It does not select new patches, transcribe a new song, generate a kit or extract vocals. Reassess sound choices for each reference. Do not include personal racks, recordings, commercial samples or plugin states in the shared skill.

## Make an empty local project once

    python scripts/live_arrange.py starter approved.flp starter.flp

Use a fresh file in the same directory or an existing directory of equal ASCII path length. FPC stores fixed-width paths in this layout. When paths change, the helper copies the local drum samples and rewrites the paths. Keep that folder available to all projects that use it. The two empty vocal slots point at silent WAVs. Check the starter contains no notes, markers, Playlist clips or original vocal paths.

## Populate it for each prepared arrangement

    python scripts/live_arrange.py arrange starter.flp output.flp --folder prepared --marker-file sections.mid --bpm 116 --bars 87

Choose the actual tempo and bar count including pickup and tail. Supply constant 4/4 and a MIDI marker at tick zero. Use distinct section markers. Place single-track MIDI files under prepared/MIDI with the following names. Empty tracks can represent unused parts. Use note performances without pitch bends, automation or sustain pedal events. Bake needed sustain into note lengths first. This builder transfers notes only.

| MIDI file | Rack role |
| --- | --- |
| FPC.mid | 36 kick, 38 snare, 42 closed hat |
| Night Pulse.mid | Serum 2 bass |
| Palm.mid | Serum 2 chords |
| Rim.mid | 37 rim, 39 snap |
| Shaker.mid | 42 shaker, 46 open hat |
| Log.mid | 41, 43, 45, 47 |
| Haze.mid | Faded Keys pad |
| Felt.mid | EZkeys 2 keys |

Optional lead.wav and bgv.wav belong directly in prepared. Use aligned stereo PCM, padded to the full grid. Missing vocal files leave their lanes empty. The helper scales absolute tick positions to 96 PPQ and preserves held notes by skipping a split on that part if the boundary would cut a sustained note. Early attacks within four ticks move the relevant clip edge. Pattern numbers may change. Compare absolute note multisets, mixer settings, markers, sample paths and voice lengths. Start playback at two different sections. Confirm vocals as well as instrument patterns. The first rebuild matched 5,151 notes. A separate 120 BPM instrumental fixture passed structural checks. The user confirmed playback from bars 23 and 75 in the automatically rebuilt 116 BPM project. The separate 120 BPM fixture was structurally tested only. Later intake testing independently recovered 128 BPM from a synthetic pulse and built its 24-bar grid using supplied test MIDI. Confirm new recordings separately.

## Phase 19 with five Serum 2 instruments

The listener confirmed all six isolated parts in the Phase 18 FL Studio 26.2.3 audition, including the FPC vocal instrument. Preserve those tested states. This confirms audible playback only. The new full arrangement passed structural and offline audio checks. Native full-project playback needs separate confirmation.

Use this variant only with a prepared empty 12-channel rack matching the following order. It does not create or patch plugin states. Keep each local rack and its samples together. Save it separately from the populated project.

    python scripts/arrange_audition.py prepared.flp folder folder/Arrangement.mid full.flp --bpm 130 --bars 94

Substitute the measured tempo and length. Use the same MIDI and alignment requirements as above. Layout.json in folder maps eight MIDI basenames without extensions to channels 0 through 7. In order these are extra percussion, main drums, bass, chords, vocal chops, synth lead, pad and pluck. Channels 8 and 9 use lead.wav and bgv.wav. The helper separates main MIDI 36, 38 and 42 to channels 1, 10 and 11. Extra percussion uses 43, 46, 49 and 55. This version sends insert 8 to vocal bus 14 and 13 to music bus 15. Verify the remaining drum inserts 3, 4, 5 and 12 go exclusively to 16.

- Match each plugin state to its approved audition by role. Verify every used FPC layer by channel AND pitch. Independent kits can both use note 36. A shared pitch-only lookup in the first offline preview caused vocal slices to replace drums. Use separate sample maps and audition each group alone.
- Cut lead audio only for the exact intervals covered by the new vocal triggers. Fade the edges and keep duration unchanged. Verify silence in the replaced regions and preserve the original lead elsewhere. Listen across both boundaries.
- Check absolute note multisets after Playlist expansion, verify full-length audio offsets, and inspect the final fill. Compare exposed, dense and transition passages. Label offline balances clearly and test actual FL playback and relocated samples separately.
