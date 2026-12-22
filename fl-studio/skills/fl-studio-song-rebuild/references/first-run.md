# First run on a new computer

To set up everything at once, use [guided setup](setup.md). The steps below are the manual, offline-only route.

On Windows start with [PowerShell setup and the Windows controller](windows.md). Use the Mac commands below only on macOS.

Start in the installed skill directory. Keep projects and virtual environments outside this folder. Use an existing compatible Python environment or create an isolated one. The commands below use Python 3.12 and uv on macOS. Python's venv and pip also work. Check that FFmpeg runs on PATH.

    env_dir="$HOME/Library/Application Support/FL-Codex/analysis"
    uv venv --python 3.12 "$env_dir"
    uv pip install --python "$env_dir/bin/python" -r scripts/requirements.txt
    "$env_dir/bin/python" scripts/smoke_test.py

Skip creating the environment if it already exists. The test uses a temporary synthesized eight-bar example. A pass confirms local analysis, WAV alignment and MIDI checks. It makes no purchases, sends no audio and leaves FL Studio untouched.

## Choose a path

- For local audio, run [song intake](new-song.md#local-intake) on a copy or a read-only source. A 10-second minimum is required. The output contains pulse and key candidates. Use a confirmed downbeat and tempo to create the reference and marker MIDI. For actual notes, use supplied MIDI, transcribe by ear or use an authorized transcription service. The marker file carries timing only.
- With an existing stem pack or MIDI, inspect offsets and check [timing and drum mappings](midi.md). For an existing Controlla take, check its suffix and completed jobs before proposing any charge. Never assume the user has a connected service or wants to upload local files.
- For a new FL session on 26.2.3 or later with Serum 2, fill the [starter project](setup.md#starter-project) with the [song project builder](song-project.md). Otherwise use a saved copy of an empty project. Set the confirmed BPM. Import the aligned reference on a muted Playlist lane. Make one instrument channel and named pattern per role. Use FPC for drum samples. Open the target Piano Roll and import its MIDI from the Piano Roll file menu. Place full-length patterns at bar 1, retaining leading rests and any pickup. Assign separate mixer inserts. Start with a distinctive four-bar passage. Verify the reference can be muted independently, then compare the exported passage against the original at matched loudness. See [template setup](production.md). Avoid applying binary FLP tools to arbitrary projects.
- For Serum 2 preset scanning install zstandard and cbor2 into the same environment. For optional offline VST3 auditioning install pedalboard. Use the recipient's installed plugins. If unavailable, provide the MIDI and identify any suggested replacement sounds.
- For optional live control, follow [Windows instructions](windows.md) or [macOS instructions](connection.md). Install only when requested. A working connection is separate from local analysis. The bridge reads FL state and supports limited parameter and layout changes. It cannot construct a full project by itself. Retain a fallback with MIDI and audio for manual import.

For handoff, give the user the exact files produced and distinguish tested playback from draft material. State any remaining plugin, routing or sample dependencies.
