# Guided setup

Aim for one paste from the user, one command from you and a few clicks in FL Studio. Use plain words. The user may be a beginner producer who has never used a terminal.

## 1. Say what will happen, then run it

Tell the user in two or three sentences that setup downloads Python and audio tools into one folder (about 300 MB), adds a small controller and a blank template to their FL Studio user folder, and registers the FL connection with Codex. On Mac it also adds a login item that keeps a virtual MIDI port open, and macOS may show a background item notice. It spends no credits and uploads nothing.

From the skill folder run one command. It needs network access and writes outside the workspace, so request approval for it.

    bash scripts/setup_mac.sh
    scripts\setup_windows.cmd

It is safe to repeat. It leaves anything that already exists and differs alone, and says so. If it prints FIX FIRST, fix those items and run it again. If the FL user data folder was moved, add --user-data "folder".

## 2. Guide the clicks

Give the user the steps printed under LEFT FOR YOU **one at a time**. Wait for their answer before giving the next one. Only they can restart the app or save an open project. In FL Studio:

1. Press F10 to open MIDI settings.
2. Under Input click **Rebuild In** and turn on **Enable**.
3. Set **Controller type** to **Song Rebuild**. It may have (user) after it. If it is missing, restart FL Studio.
4. Leave their keyboards and other devices as they are.

On Windows a virtual port must exist first. Follow [step 3 of the Windows guide](windows.md#3-enable-a-dedicated-input). Live control on Windows is in beta.

## 3. Prove it works

    bash scripts/setup_mac.sh --check
    scripts\setup_windows.cmd --check

CONNECTED lists the real tempo and channels from FL. Tell the user what you can see, for example the BPM and channel names, so they can confirm it matches. If it is not connected, check that FL is open, the input is enabled and the Controller type is set, in that order. Use [Mac troubleshooting](connection.md#fl-setup-and-troubleshooting) or [Windows checks](windows.md#4-verify-before-registering-with-codex). MIDI and audio import still works without the connection.

Finish by asking which song they want to rebuild. Mention that Controlla jobs can spend credits and that you will ask first.

## Starter project

Setup adds **Song Rebuild Starter** under File → New from template. The file is also at assets/Song Rebuild Starter.flp. It needs FL Studio 26.2.3 or later and Serum 2, and holds no notes, songs or presets. Channel order is Percussion sampler 0, Drums FPC 1, Bass Serum 2 at 2, Chords Serum 2 at 3. Sixteen Mixer and Playlist tracks are named and coloured. FPC uses FL factory samples, so replace them with the song's own kit.

This is the 26.2.3 starter layout expected by [fpc_test.py](midi.md), [serum_pattern.py](serum.md) and the helpers that build on their output. Work on a copy. For leads, pads or plucks add Serum 2 channels to the working copy. The 12-channel rack in [live arrangements](live-arrange.md) is a different layout and is not included. If the user has no Serum 2, keep the MIDI and use their own synths.

## Undo

Run the setup command with --remove. It removes the login item and the Codex registration, and lists the folders the user can delete.
