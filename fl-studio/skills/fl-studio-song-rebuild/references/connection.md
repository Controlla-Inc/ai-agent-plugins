# Mac connection

Tested on Apple silicon with FL Studio 26.2.3 Producer Edition, scripting API 46 and Serum 2 VST3. Other versions require verification. The supplied controller adapts [fl-studio-mcp](https://github.com/jagdeepsinghdev/fl-studio-mcp/tree/e69bf93e106640002d3c9a009d4abf93267019e0) under the included MIT license. It accepts four local actions and has no arbitrary Python execution endpoint. Processes with write access to its working folder can submit changes. Only enable the controller for the dedicated virtual input.

## Existing installation

Check the current MCP tools and call fl_state. If unavailable, check codex mcp get flstudio. Test the same file protocol from the skill root with an interpreter containing mcp. This call targets the active FL project.

    PYTHONPATH=scripts python -B -c 'from server import fl_state; print(fl_state())'

A real response contains tempo, transport and live channel names. Tool discovery alone proves only that the server starts. The folder name Song Rebuild must match on both sides. A custom FL user-data directory requires updating both Python paths.

## New setup when requested

Use [guided setup](setup.md) first. The steps below are the manual route, which compiles the MIDI ports with Command Line Tools and must be restarted after logout.

From a stable skill folder on macOS with Command Line Tools, uv and Codex CLI, inspect existing files and configuration first. Stop if a different controller or registration would be overwritten. Preserve backups. Use the local user account. Install dependencies in a dedicated environment outside this skill. Run these steps selectively, skipping working components.

    state="$HOME/Library/Application Support/FL-Codex"
    hw="$HOME/Documents/Image-Line/FL Studio/Settings/Hardware/Song Rebuild"
    mkdir -p "$state" "$hw"
    uv venv --python 3.12 "$state/env"
    uv pip install --python "$state/env/bin/python" 'mcp>=1.12,<2' mido
    cp -n scripts/device_Rebuild.py scripts/LICENSE "$hw/"
    clang -Wno-deprecated-declarations -framework CoreMIDI -framework CoreFoundation scripts/bridge.c -o "$state/RebuildBridge"
    launchctl submit -l local.songrebuild.bridge -o "$state/bridge.log" -- "$state/RebuildBridge"
    codex mcp add flstudio -- "$state/env/bin/python" "$PWD/scripts/server.py"

The virtual ports hold the FL controller open. Communication uses files. Do not launch duplicate ports. After logout check launchctl list local.songrebuild.bridge and start it again only if absent. To remove the registration use codex mcp remove flstudio. To stop the session service use launchctl remove local.songrebuild.bridge. Leave existing working paths in place if Codex already references them.

## FL setup and troubleshooting

1. F10 → MIDI. Select Rebuild In by name, enable it and choose Song Rebuild (possibly suffixed user). Give Rebuild Out the same unused port number. Port 0 worked here. Keep master sync off. Refresh can select a different row. Check the row before each change. Update MIDI Scripts checks vendor content.
2. View → Script output → Rebuild In → Reload script after installing or editing. Check for v3 loaded and File connection ready. A single reload can replace a restart. Close floating Script output before interacting with the main window.
3. A three-second timeout calls for one diagnostic check. Verify the ready timestamp and matching request and reply IDs. On this Mac, opening files in Application Support from embedded Python raised FileIO SystemError. Moving both endpoints to the controller folder fixed it. Read complete JSON from reply.tmp and match the fresh request ID. The embedded rename step previously failed. A MIDI ping of 43 proves only the output path.
4. fl_state returns global indices. fl_parameters reads the first 100 generator parameters. A stock sampler can return Plugin not valid. Inspect the error field even when MCP transport succeeded. fl_serum and fl_layout write to a stopped project. Check for active recording, user changes and the correct template before submitting. Don't rely on names or indices surviving a project switch.
5. Desktop menus and detached panels can give stale coordinates. Prefer the accessible Add and File menu items by name. If the picker selects an unintended effect, undo it and verify Master slots. Avoid blind shortcut sequences. Use the verified Browser item or ask for one manual load when focus is unreliable.

[Image-Line MIDI settings](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/envsettings_midi.htm) and [scripting API](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/midi_scripting.htm).
