---
name: controlla-voice
description: "Make music with the Controlla Voice connector on audio files on this computer: swap a vocal into an AI voice (or into the voice from another recording), split a song into stems, generate an original song from a prompt or lyrics, remix a track in a new style, clone a song's drum kit, transcribe a song to MIDI, or train a custom voice. Uploads local files, waits for the job, and saves the results to disk. Use whenever the user asks for any of these, names Controlla, or points at an audio file and wants it changed, split, re-sung, remixed or turned into MIDI, even if they don't name the skill."
compatibility: "An AI agent that can run local commands (Claude Code, Codex, Cursor, GitHub Copilot and others) with the Controlla Voice connector (https://api.controlla.xyz/mcp) connected. Needs curl. Paid Controlla Voice plan; jobs spend the user's credits."
---

# Controlla Voice

The connector's own tool descriptions say what each tool takes. This skill covers what an agent
with a shell adds: getting audio **from disk into Controlla** and the results **back onto disk**,
without the user copying links around.

## 0. Before anything that spends credits

1. If no `controlla` tools are available, the connector isn't signed in. In Claude Code: run
   `/mcp`, pick the Controlla server, choose **Authenticate**, and sign in in the browser.
   It needs a paid Controlla Voice plan.
2. Call `get_credits`. For anything bigger than a single short job, also call `get_pricing` and
   tell the user roughly what it will cost before starting. `create_song_to_midi` is free; every
   other `create_*` tool spends credits.
3. Never retry a `create_*` call that returned a `job_id`: each call creates (and charges) a new
   job. If a call errored without a `job_id`, fix the cause before calling again.

## 1. Getting a local file in

For a file on this computer (anything not attached in a chat and not a public link):

1. `upload_audio` with `filename`, `content_type` and `size_bytes` (get the size with
   `stat -f%z "$F"` on macOS, `stat -c%s "$F"` on Linux). Content types: `audio/mpeg` (mp3),
   `audio/wav`, `audio/ogg`, `audio/flac`, `audio/mp4` (m4a), `audio/webm`. Other formats
   (aiff, video): convert first, e.g. `ffmpeg -i in.aiff out.wav`.
2. PUT the bytes with **every** header the tool returned, exactly as returned:

   ```bash
   curl -sS --fail-with-body -X PUT --upload-file "$F" \
     -H "<returned header>: <value>" \
     -H "<next returned header>: <value>" \
     "$UPLOAD_URL"
   ```

   The returned `Content-Type` is `application/octet-stream` whatever the audio is: send it as
   returned, not the audio type, or the signed URL rejects the upload. The URL accepts one upload. A `412` on a retry means the file is already stored: carry on.
3. Call `analyze_upload` every ~5 seconds until `analytics_status` is `completed`. It also returns
   `audio_type`, `tempo_bpm`, `key`/`scale` and the vocal range: mention the useful bits to the
   user (e.g. "120 BPM in A minor, a solo vocal").

For a public direct link (not a Google Drive or Dropbox preview page), `import_audio` with `url`
skips steps 1–2.

A job takes at most 10 minutes of audio (voice training excepted). For a longer file, ask the
user which part they want, or use `start_time`/`end_time` where the tool supports them.

## 2. Picking a voice

`list_voice_models` with a `query` (a name or a style such as "soulful female"). The user's own
voices come first. Match the voice's gender to the source vocal when you can; when it differs,
set `semitones` (+12 male source → female voice, -12 the reverse). If the user hasn't chosen,
show two or three options with their names rather than picking silently.

Anything that uses a voice from a recording (`create_instant_voice_swap`,
`voice_reference_audio_file_id`, `create_voice_training`) needs the consent attestation. Ask the
user to confirm both points in plain words; never set those fields for them.

## 3. Waiting for the job

`create_*` returns at once. Poll `get_job` at the cadence the tool description gives (10–15 s
for swaps and stem splits, ~30 s for song generation, remixes and drum kits, minutes for
training). Tell the user it's running and roughly how long it takes, instead of going silent.
On `failed`, show `error.message`, and only resubmit if `error.retryable` is true and the user
agrees, because resubmitting charges again.

## 4. Saving the results

When the job is `completed`, call `download_output` and save every output with curl:

```bash
OUT="<folder>"; mkdir -p "$OUT"
curl -sS --fail -L -o "$OUT/<filename from the tool>" "<url>"
```

- Default folder: next to the source file, in `<source name> - Controlla/`. For songs generated
  from text: `~/Music/Controlla/<title or prompt slug>/`. Use the user's folder if they named one.
- Keep the filenames the tool returns. A song generation can return more than one take
  (`results`, one entry per take): save them all, and say how many there are.
- Finish by listing the saved paths. On macOS, offer `open "$OUT"`.
- The links work for about a week and act like the file itself: don't paste them into shared
  places. If one has expired, call `get_job` again for a fresh one.

## Common requests

| The user says | Do |
|---|---|
| "Make this vocal sound like X" / "sing this in X's voice" | upload → `list_voice_models` → `create_voice_swap` (a full mix is fine: the vocal is isolated first) |
| "Use the voice from this other clip" | upload both → consent → `create_instant_voice_swap` |
| "Split this into stems" / "get me the acapella" | upload → `create_stem_split` (pick `stems`: e.g. vocals + instrumental, or drums/bass/…) |
| "Make me a song about…" | `create_song_generation` (no upload) |
| "Redo this song as …" | upload → `create_song_remix` with a style prompt (omit `lyrics` to keep the words) |
| "Give me the MIDI" | upload → `create_song_to_midi` (free) |
| "Clone the drums" / "make a drum kit from this" | upload → `create_drum_kit` |
| "Train my voice" | upload several clean recordings of one singer → consent → `create_voice_training` (it takes a while; the voice then appears in `list_voice_models`) |
