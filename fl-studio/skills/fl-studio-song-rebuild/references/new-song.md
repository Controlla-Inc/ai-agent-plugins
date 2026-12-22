# Start a new song from one recording

Use the selected WAV, MP3 or downloaded Controlla take. Reuse only same-take jobs and inputs. Keep billing and job IDs with the project. Check prices and authorized budget before chargeable work. Never upload a song to a third party merely to analyze local tempo. Preserve the source unchanged. No previous project audio should enter the new song automatically.

## Local intake

Requires Python 3, NumPy, SciPy, mido and FFmpeg. Choose fresh output paths. The analysis pass takes at least ten seconds of source music and uses no remote service.

    python scripts/song_intake.py mix.wav analysis

Read Intake.json. Compare pulse candidates across thirds, test half/double time and listen for tempo drift. Key rankings are heuristic. On a known minor-key mix the correct key ranked second. Confirm tonic and mode from harmonic resolution, bass and chords. Use the source digest for duplicate checks. Identify the first downbeat by ear and waveform. The fixed 4/4 builder requires a confirmed constant tempo. For a changing tempo, use a tempo map or prepare an aligned copy and verify against the original.

    python scripts/song_intake.py mix.wav prepared --bpm 120 --downbeat 0.25

Substitute measured values. The downbeat is in seconds from source start, within the first bar. Zero starts on bar 1. A positive time preserves the pickup by padding to the start of bar 2. Check duration, offset and tail. Checks/Reference.wav stays outside the playable arrangement. Grid draft.mid marks eight-bar intervals only. Replace these with actual musical sections and retain a marker at tick zero.

## Prepare and build

Obtain or reuse the actual stems, drum kit and transcription. Keep raw files and job IDs. Apply the measured offset separately to each stem and MIDI. Check transients at multiple points. Audition rhythmic and harmonic parts and remove leakage. Match kit, presets and effects against the new source. Do not assume the previous song's patch choices or accessory percussion are correct.

For the exact local live starter, prepare trimmed and level-matched PCM16 48 kHz main one-shots. A short ASCII destination path is needed for fixed-length FPC paths. Use a new kit folder and retain the starter dependencies.

    python scripts/fresh_kit.py starter.flp kit/rack.flp kick.wav snare.wav hat.wav

This changes only the three assigned main pad states. It leaves all auxiliary instruments, silent placeholders and inactive pads linked to the starter. The path test reused known samples and verified the copied states. Audition new sounds in FL before approval.

Use live-arrange.md to populate prepared/MIDI and optional aligned vocals, then run live_arrange.py arrange with the new rack, actual marker file, BPM and bar count. The reference alone does not provide playable notes. Empty roles must be explicitly silent. Adapt the rack when the song needs different instruments. Keep all non-vocal parts editable. Check a distinctive section, then complete and compare the full arrangement and package assets. Avoid repeating validated setup phases unless a dependency or layout changes.

## Controlla take selection and conflicting estimates

For a generated take with a numeric suffix, look up the parent job with get_job and verify the exact filename suffix and result grouping before selecting it. Do not default to the first result. Store the parent ID, zero-based output index, filename and file digest locally. Do not save signed download links. For an existing Controlla-hosted result, import_audio can return an audio_file_id for the selected output link. Poll analyze_upload until complete and preserve that ID for same-file reuse. Check the actual tool descriptions and prices each time.

Keep the provider's BPM and key estimates separate from the working grid. If a half-time alias leads globally, check each third and compare clicks on several widely spaced passages. A small BPM discrepancy can accumulate more than a beat over the song. Measure first downbeat separately from first sound. Pad at the target sample rate and keep raw analysis jobs on the unpadded source. Use isolated bass and harmonic resolution to resolve uncertain key rankings. Leave the MIDI key signature unset until confirmed. Replace regular guide markers with audible transitions, including short turnarounds.

For a listening project use an attenuated copy if needed. Keep the reference out of the live instrument mix. Check the audio clip uses full-file offsets, the MIDI and FL marker ticks agree, and the source duration including pickup and tail fits the grid. A reference project is a listening aid only.

For the next stage check existing jobs, then use create_song_to_midi with the verified BPM. Check current pricing and budget before create_stem_split. Include kick, snare and cymbals if reusing that split in create_drum_kit with the same audio_file_id and stem_split_job_id. Poll get_job and retrieve outputs via download_output. Do not regenerate or swap voices unless requested.

## Review Controlla results before instrument design

Preserve the complete output list and unmodified files. Select primary stems by output type. Multiple alternates can share the same type. Compare several high-energy windows against the same source using cross-correlation. A shorter vocal file may need only tail padding. Check the attack alignment separately. Use common attenuation when resampling to keep peaks below clipping. For a five-lane review, combine lead, backing vocals, drums, bass and a residual made by subtracting bass and drums from the instrumental. Check the residual sum before exporting. Do not also play overlapping stems.

    python scripts/grid_midi.py raw.mid Intake.json Arrangement.mid aligned.mid

This helper uses the intake pickup and tempo, converts absolute event times to 960 PPQ, preserves named markers and checks note counts. Optional --correction-ms is a measured global shift. Do not use a drum-specific shift on every instrument. Compare the final MIDI notes with the last audible hits. If the transcription ends early, check tool pricing and transcribe a short overlapping tail. Confirm whether timestamps start at zero for the excerpt. Add the source start exactly once and splice at a tested section boundary. Keep the original MIDI. Instrument labels are guesses. If bass contains chords, use the isolated bass output for a separate same-service transcription when permitted. Keep fills and rests and listen before deciding key.

Inspect all drum pitches including alternative kicks, rim, clap and open cymbal. Compare detected attacks against drum stems. Merge coincident layers only when targeting the same pad. Retain original pitches in a guide. Listen to the reconstructed pattern against the drums before committing. Verify FPC layers by channel ID rather than assuming plugin order. Keep kit folders short enough for fixed-width native paths.

## Phase 17 playback checkpoint

The listener confirmed aligned stems at bars 30 and 70 in the 130 BPM test arrangement. For other songs choose two separated, busy sections from their own map. Record the project version and bars. This checks stem playback only.

## Phase 18 instrument audition

1. Choose short passages where each part is exposed. Compare a suspected bass transcription with the bass stem. Inspect upper harmonics and attacks in the residual every sixteenth when a high lead disappears or leaks into the bass MIDI. Rebuild the phrase by ear, preserving rests. Mark uncertain pitches and accompaniment bleed.
2. Use four bars per role, one channel, pattern, named marker and mixer insert each. Save a separate Song mode audition with the parts in succession. Keep reference audio outside the playing instrument path.
3. Start with an appropriate preset or Init. Match register and envelope before unison and filter cutoff. Compare several nearby cutoff settings on identical notes. A normalized spectrum can shortlist candidates. Listen for envelope, rhythm and timbre against the source. A multi-instrument residual limits how closely one patch can match.
4. Store VST3 host state, MIDI, normalized controls, displayed values and a fresh-instance render. Compare the reloaded audio to the original render. Host getters can disagree even when playback sounds similar. Flag discrepancies and verify in FL before treating recall as confirmed.
5. For rhythmic vocals, cut on rounded absolute beat boundaries, apply short edge fades and one shared gain. In a dedicated FPC instance map slices to consecutive unused MIDI numbers. Replace every velocity layer, verify file paths and check choke groups, pad tuning and tails. MIDI selects and times pads. Use pad tuning to change pitch. Preserve the original vocal stem.
6. Audit clip lengths, positive note durations, absolute note counts, routes, markers, plugin chunks and sample paths after saving. Supply a level-matched comparison and distinguish direct slice previews from plugin renders. Confirm in FL before building the full arrangement.

## Phase 33 repeat rebuild

On a second song, reuse the verified rack, mixer topology and patch recipes. Record the selected take including its suffix. Check the new waveform, tempo, origin, key and kit independently. Validate drum attacks across the beginning, middle and end. A service estimate one BPM above the measured rate produced over a second of drift in a three-minute song. Preserve the original pickup by padding to a later downbeat and use one origin for stems, raw transcriptions, slices, markers and exports.

- Check the elapsed time map in each transcription. Compare the last MIDI drum hit with the last strong separated transient and check for missing measures. Recover confirmed attacks from kick, snare and cymbal stems. Audition decay as well as spectral fit when choosing a generated kit. If a role is missing, document which same-take hit was repurposed.
- If other instruments leak into the bass MIDI, transcribe the isolated bass and inspect gaps and octave changes against the bass audio. Before converting monophonic durations, pair each onset with its **next** onset and the final one with the arrangement end. Cap the transcribed duration at that gap. Run `python scripts/check_note_lengths.py Bass.mid Keys.mid` before assembly. The default warning catches parts with at least 75% of gates at 25 ms or less. Compare to intended articulation. Run check_scheduled_part.py separately after assembly. A project can match a defective MIDI file exactly.
- Audition exposed opening chords and the first melodic answer before changing global EQ. Separate low notes and upper partials on short windows and resolve ambiguity by listening. Check the synth sustain, release and octave balance alongside filter motion. When replacing a vocal passage with FPC, retain its original, soften boundaries, mute only the replaced range and test the handoff.
- Verify each new synth state inside its channel, all FPC paths and MIDI schedules, mixer assignments and silent sidechain sends. Check for stale media and old automation. Render the actual FLP. Compare sparse and full passages in the same two-bar player. For group prints test the opening separately even when later sections null closely. Use the full render minus verified vocal and drum passes if independent music varies, then check the complete sum and disclose the derivation.
