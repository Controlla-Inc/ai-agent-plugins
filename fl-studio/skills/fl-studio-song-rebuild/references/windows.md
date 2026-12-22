# Windows setup

[Guided setup](setup.md) runs steps 1, 2 and the registration in step 4 with one command, using its own environment in %LOCALAPPDATA%\FL-Codex\env. You still need the MIDI input in step 3. The rest of this page is the manual route.

Use the offline workflow first. Add the optional controller for live project state, plugin parameters, Serum controls and mixer layout. The controller needs a dedicated MIDI input so FL runs its idle callback. The requests themselves are files in the controller folder. The Mac CoreMIDI program is unnecessary on Windows.

## 1. Check audio and MIDI locally

Extract the ZIP. Put the folder containing SKILL.md at `%USERPROFILE%\.codex\skills\fl-studio-song-rebuild` or under your custom Codex home. Keep the folder there. Restart Codex if needed. Try this prompt.

> Use $fl-studio-song-rebuild on Windows. Check Python and FFmpeg, run the offline test and tell me which features are ready. Leave my FL project and paid services alone.

For manual setup use PowerShell with Python 3.12 and FFmpeg on PATH. Use the same window for the following commands. Adjust the Python launcher if needed. The isolated environment lives outside the skill so updating the download preserves dependencies.

```powershell
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$skill = Join-Path $codexHome 'skills\fl-studio-song-rebuild'
$scripts = Join-Path $skill 'scripts'
$venv = Join-Path $env:LOCALAPPDATA 'FL-Codex\env'
$python = Join-Path $venv 'Scripts\python.exe'
Get-Command ffmpeg -ErrorAction Stop
if (!(Test-Path -LiteralPath $python)) { py -3.12 -m venv $venv }
& $python -m pip install -r "$scripts\requirements.txt"
& $python "$scripts\smoke_test.py"
```

Expect PASS with 120 BPM, eight bars and a stereo WAV. Follow [first run](first-run.md#choose-a-path) for real songs. For keyboard hints use Ctrl in place of Cmd for MIDI import and mixer assignment, or use FL menus. In the Piano Roll, select File → Import MIDI file on an empty target. Use your installed VST3 instruments and export a WAV in FL. Check the opening, a busy passage and the ending. Windows FLP files, plugin state and FPC paths need validation on the recipient's machine. Use MIDI and WAV import when template checks fail. Avoid the Mac batch render commands.

## 2. Optional controller installation

Use a personal local folder. Any process that can write requests there can change a stopped project. Avoid shared or synced controller folders. Check [FL Studio File settings](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/envsettings_files.htm) for the exact **User data folder**. It should contain Settings. The setup uses the supplied path even if Documents has moved. Do not choose the FL application folder. Open FL once before setup.

```powershell
& $python -m pip install 'mcp>=1.12,<2'
$data = (Read-Host 'Paste the FL Studio user data folder path').Trim('"')
$controller = Join-Path $data 'Settings\Hardware\Song Rebuild'
& $python "$scripts\setup_windows.py" --user-data $data
```

Check the preview. If correct, install the script and its license.

```powershell
& $python "$scripts\setup_windows.py" --user-data $data --install
```

The installer leaves matching files in place and refuses to overwrite changed files. For an upgrade, disable the controller in FL, close FL, back up and move the old Song Rebuild folder outside Hardware, then repeat the setup. Keep the old copy until the new one works.

## 3. Enable a dedicated input

Use an existing unused virtual port or create one. Leave physical keyboards and other controllers alone.

- On systems with [Windows MIDI Services and the MIDI Console](https://github.com/microsoft/MIDI/blob/main/docs/tools/console/index.md#loopback), inspect `midi loopback list` and `midi loopback create --help`. If these options are available and no dedicated pair exists, run `midi loopback create --name-a "Rebuild In" --name-b "Rebuild Peer" --save-to-config` once. Only the Rebuild In input is needed.
- On compatible systems with [loopMIDI](https://www.tobias-erichsen.de/software/loopmidi.html), create one port named Rebuild In and keep loopMIDI running.
- In FL open [Options → MIDI settings](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/envsettings_midi.htm) or press F10. Refresh the device list. Under Input select the dedicated port, enable it, and choose Song Rebuild in Controller type. Keep the corresponding output disabled to avoid feedback. For a missing script, restart FL after saving your work and recheck the user data folder.
- In View → Script output, choose the dedicated input. Check for File connection ready. Run only one controller instance against the folder.

## 4. Verify before registering with Codex

Save the project and use a stopped test copy. This check should return the current BPM, transport and channel names.

```powershell
& $python "$scripts\server.py" --controller-dir $controller --check
```

If the request times out, inspect Script output, compare the installed folder with the command and confirm the correct input is selected. If File connection unavailable appears, check write access and the exact local data path. Leave Windows protection settings intact. Use the offline workflow until the check succeeds.

For Codex CLI users, inspect existing servers with `codex mcp list`. If flstudio is unused, register once.

```powershell
codex mcp add flstudio -- $python "$scripts\server.py" --controller-dir $controller
```

Alternatively configure a local stdio server named flstudio with the full Python executable path as the command and three separate arguments containing the full server.py path, `--controller-dir`, and the full controller folder. Restart Codex and ask it to call fl_state. Confirm the BPM and channels match FL before editing. The offline test cannot confirm FL playback. Test any edits on a copy.

To disconnect, disable the dedicated input. Remove only a registration you created with `codex mcp remove flstudio`. To uninstall the controller, close FL and move its dedicated folder out of Hardware. Preserve other MIDI devices and any project media.
