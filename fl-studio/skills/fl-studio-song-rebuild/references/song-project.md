# Song project builder

Turn prepared parts into a complete FL Studio project with one command. Use this for a first version on any computer where [guided setup](setup.md) has run. The user only opens the finished file.

## Prepare one folder

| Put here | What |
| --- | --- |
| MIDI/ | Any of Drums, Percussion, Bass, Chords, Lead, Pad, Pluck, Vocal chops, each as .mid |
| Kit/ | Drum one-shots named by MIDI note, such as 36 kick.wav, 38 snare.wav, 42 hat.wav, 46 open.wav |
| Chops/ | Vocal slices named by the note that triggers them, such as 36.wav |
| Sounds/ | Bass, Chords, Lead, Pad or Pluck as .vst3preset, from [serum_render.py](serum.md) |
| lead.wav, bgv.wav | Vocals that start at bar 1, including leading silence |

At least one MIDI part is required. Everything else can be added later with a new build. Put all MIDI on the song's grid at the real tempo first, using [MIDI and drums](midi.md). Assign each part by listening. Main drums use 36, 38 and 42. Other drum hits move to Percussion automatically.

## Build

Use the Python that setup installed. On Mac it is ~/Library/Application Support/FL-Codex/env/bin/python and on Windows %LOCALAPPDATA%\FL-Codex\env\Scripts\python.exe.

    python scripts/song_project.py prepared "Documents/FL Rebuilds/My song" --bpm 130 --sections "1:Intro" "9:Verse" "17:Chorus"

It creates a new folder with the project, its samples and the MIDI, splits the parts into named patterns by section, adds Playlist markers and checks that every note arrived. It never overwrites a folder. FPC needs a fairly short folder path with plain letters. Keep the finished folder where it is, because the drum sounds use full paths.

## Then

1. Ask the user to open the .flp, or open it for them, and press play in SONG mode.
2. Read fl_state and compare the tempo and channel names if the connection is working.
3. Tell the user which synths are still on the Init sound. A build without Sounds plays the right notes with plain synths. Design each sound with [preset selection](presets.md) and [Serum matching](serum.md), then build a new version or adjust the open project through fl_serum.
4. Compare against the original section by section. Ask what sounds wrong and fix one thing at a time. Save hand edits under a new name, because a rebuild starts from the starter again.

Only notes are transferred. The builder reports pitch bends and sustain pedal use so they can be recreated. Mixer levels start neutral and need a [mix pass](mix.md).

## Evidence

One command rebuilt a 106-bar song at 135 BPM with eight MIDI parts, 16 vocal slices, five Serum states and two vocals. All 3,075 notes, the five Serum states and the routing matched the project assembled step by step earlier. The user played the builder's project in FL Studio 26.2.3 on Mac and confirmed it sounded right. fl_state returned its tempo and all 12 channels. Windows playback still needs a listening check.
