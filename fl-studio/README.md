# FL Studio Song Rebuild

A Codex skill for rebuilding a reference track in FL Studio. Start with a recording, stems, MIDI or a connected Controlla Voice take. Codex can help identify the tempo and key, prepare editable instrument parts, match sounds in Serum 2, map FPC drums and compare the result with the original.

**[Download FL Studio Song Rebuild (ZIP)](https://raw.githubusercontent.com/Controlla-Inc/ai-agent-plugins/main/fl-studio/fl-studio-song-rebuild.zip)** · [Browse the skill](skills/fl-studio-song-rebuild)

## Windows and Mac

**[Windows setup](skills/fl-studio-song-rebuild/references/windows.md)** · [Mac setup](skills/fl-studio-song-rebuild/references/first-run.md)

One ZIP covers both platforms. Start with the offline check. Windows users can then add the optional MIDI controller and verify the connection against an open FL Studio project. The Windows tests use a simulated FL session. Live Windows playback still needs confirmation.

## Install

1. Unzip the download. Find the folder named `fl-studio-song-rebuild` containing `SKILL.md`.
2. Copy that folder into `~/.codex/skills/` on Mac or `%USERPROFILE%\.codex\skills\` on Windows. If you use a custom Codex home, use its `skills` directory. Keep a backup if you already have a version installed.
3. Start a new Codex session. Restart Codex if the skill is missing. Paste this prompt.

> Use $fl-studio-song-rebuild to check my setup and run the offline test. Tell me what works before opening FL Studio or using any paid services.

For manual setup see the [first-run guide](skills/fl-studio-song-rebuild/references/first-run.md). The test uses generated audio and takes no credits.

## Try a song

Attach a WAV or MP3 and paste this prompt.

> Use $fl-studio-song-rebuild to analyse this track locally. Identify the tempo, key and first downbeat. Help me rebuild four bars of the hook with editable bass, chords and drums. Ask before uploading my audio or spending credits.

For a Controlla track, supply the full take ID including the final number. Ask Codex to check existing results and quote any additional jobs.

## What you need

- Codex with local file access. Audio analysis uses Python, NumPy, SciPy, mido and FFmpeg.
- FL Studio to open projects and audition parts. The live bridge and specialized project tools were tested on Apple silicon with FL Studio Producer Edition 26.2.3. Windows live control is in beta. It uses a dedicated MIDI input and a local controller folder.
- Your own copies of any plugins you choose. Serum 2, Kickstart 2 and Controlla Voice are optional. Their licenses and credits are separate.

The skill includes instructions, helper scripts and optional [Windows](skills/fl-studio-song-rebuild/references/windows.md) and [Mac bridges](skills/fl-studio-song-rebuild/references/connection.md). It includes no recordings, paid presets or ready-made FLP. Direct FLP editing requires a compatible local rack. For other setups, use the MIDI and audio import workflow. Back up projects before editing. Check transcription, sound and timing by ear.

The adapted FL Studio MCP components retain their [original license](skills/fl-studio-song-rebuild/scripts/LICENSE).
