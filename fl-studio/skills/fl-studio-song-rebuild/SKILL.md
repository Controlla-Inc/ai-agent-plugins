---
name: fl-studio-song-rebuild
description: Rebuild an uploaded, local or Controlla Voice song as an editable FL Studio project. Use for FL Studio MIDI preparation, Serum 2 sound matching, FPC pad mapping, MCP setup and reusable production templates.
---

# FL Studio Song Rebuild

Work from the user's selected take. Preserve raw files, the current session and an untouched template. Make a named working copy before editing. Track source identity, job IDs, BPM, key, sample rate, origin, paths, routing, pad maps, listening notes and unresolved checks in the project folder. Keep personal material and credentials outside this skill.

## Set up for the user

When the user has just installed this skill, asks to be set up, or fl_state is unavailable, do the setup for them. Follow [guided setup](references/setup.md). Run one command, then walk them through the few FL Studio clicks one at a time. Avoid handing them a list of commands. For offline work only, use [first run](references/first-run.md).

## Start with a useful test

The shared skill includes a blank [starter project](references/setup.md#starter-project) and no commercial plugins, presets or samples. Treat project-specific names and numbers in advanced examples as test fixtures.

- Inspect existing deliverables, the actual FL connection and available instruments. Follow [Windows setup and connection checks](references/windows.md) or [Mac setup and connection checks](references/connection.md) when configuring, troubleshooting or editing through MCP. Keep unrelated MIDI devices unchanged.
- Verify the template and channels by name and route. Use [template and controls](references/production.md) for the layout, focused shortcuts, parameter tests and save workflow.
- For a new workflow, prove a short distinctive passage before expanding to the full arrangement. If automation stalls, tell the user promptly which step failed and what's preserved. Avoid repeating a timed-out interaction. Continue independent work. If one manual action is unavoidable, identify the exact control.
- If live access is unavailable, provide working MIDI, samples, a reference mix and clear import instructions. State which native checks remain open.

## Obtain and prepare the song

For a new recording begin with [single-song intake and kit preparation](references/new-song.md). After stem playback, follow the [instrument audition and recall checks](references/new-song.md#phase-18-instrument-audition). For a first full version use the [song project builder](references/song-project.md), which places every part, drum sound, vocal and Serum state in one command. Use the confirmed local starter when compatible and skip repeated setup tests. For another take follow the [repeat rebuild checks](references/new-song.md#phase-33-repeat-rebuild), including independent MIDI duration checks before rendering.

Reuse matching completed work when appropriate. For a fresh rebuild, use only the chosen mix and this run's outputs. For new Controlla jobs, check current price and balance, follow the user's budget, and use the connected tools' current upload, analysis, creation, polling and download instructions. Generate or remix only when requested. Check the chosen take before splitting. Request needed stems, song-to-MIDI and regenerated drum one-shots. Reuse an eligible same-file drum separation. Resume pending jobs by ID before resubmitting. Keep Controlla billing separate from Codex usage.

Read [MIDI and drums](references/midi.md) for the included conversion, timing, mapping and test scripts. Verify BPM at beginning, middle and end. Distinguish a fixed pickup from drift, test half/double time and preserve variable tempo when appropriate. Keep leading silence. Work from a common origin and sample rate. Retain defining riffs, syncopations, voicings and rests.

## Match and deliver

When a compatible live rack is already available, use [reusable live arrangements](references/live-arrange.md) to build directly from prepared MIDI, section markers and optional aligned vocals. For five Serum parts and MIDI vocal chops use the [audition rack variant](references/live-arrange.md#phase-19-with-five-serum-2-instruments). Preserve the original rack and verify the new song independently.

For Serum matches, shortlist installed patches with [preset selection by role](references/presets.md), then read [Serum matching and recall](references/serum.md) before rendering or packaging. Verify the sound and the displayed parameter values independently.

Listen to sparse and dense passages, transitions and the ending. Identify attack, decay, tone, movement, stereo spread and space per audible layer. Use stems to clarify details and compare decisions against the full mix. A/B at matched loudness with the same MIDI. Preserve editable notes and document exact patch settings. Save native Serum presets if possible and test recall. Mark printed substitutes clearly.

Verify every used pad and every instrument route, then mute redundant guide audio. Check reference exclusion, clips, tempo, automation, missing samples, unintended effects and clipping. Render and compare matched sections. Save a versioned FLP and a zipped loop package including required samples. Reopen a copy with temporary paths unavailable before claiming portability. Report plugin dependencies, approximations, failed controls, untested audio and the exact files delivered.

When improving the skill, record reproducible fixes and their tested version in the relevant reference. Keep project-specific paths, songs, samples and untested claims out of the shared package.

For full hooks read [Chorus assembly and checks](references/chorus.md) before arranging or packaging.

After the hook plays in both modes, follow [full-song arrangement and quality checks](references/full-song.md) on a fresh copy.

For the post-playback mix pass follow [reference matching and loudness checks](references/mix.md).

After mix approval follow [Playlist conversion and delivery](references/delivery.md) for editable and printed versions.

After verifying mid-song playback, use [section editing](references/sections.md) for independent instrument patterns and Playlist markers.

For independent kick, snare and closed-hat patterns after section approval, use [separate drum lanes](references/drum-lanes.md).

When independent drum faders are needed after confirming lane mutes, follow [drum mixer routing](references/drum-mixer.md).

For one rhythm fader and aligned remix exports after individual Mixer confirmation, follow [drum bus and group prints](references/drum-bus.md).

For separate vocal, music and rhythm faders, see [three group faders and the one-command finishing workflow](references/mix-buses.md). Use the shortcut only on a compatible prepared paired project.

Prefer playable instruments and Piano Roll notes for all non-vocal parts in editable deliveries. See [live instrument reconstruction](references/live-parts.md). Keep aligned prints as separate backups.

For hyperpop, use [sound design and listening tests](references/hyperpop.md) to audition FM plucks, bass articulation, gated chords, pitch motion and transition effects.

When preparing a master or aligned exports, use the [native FL render and stem checks](references/delivery.md#native-masters-and-exports-phase-32) and test playback copies against their WAVs.
