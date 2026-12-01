# Controlla plugins for AI agents

Make music with your AI agent. These plugins connect agents like Claude Code, Codex, Cursor and
GitHub Copilot to [Controlla Voice](https://voice.controlla.xyz/mcp) and your DAW.

- [`controlla/`](#controlla): swap voices, split stems, generate and remix songs, clone drum kits and get MIDI from your agent, on the audio files on your computer (Claude Code and other agents)
- [`ableton/`](#ableton): build an AI song into an editable Ableton Live session, or [score a video clip](#score-a-video-music-to-movie) in Ableton (Claude Code and other agents)
- [`logic/`](#logic-chatgpt): rebuild an AI song as an editable Logic Pro session (ChatGPT)

Each plugin folder is packaged two ways:

- **Claude Code plugin**: `.claude-plugin/plugin.json`, `.mcp.json` and `commands/`
- **[Agent Plugins 1.0](https://agent-plugins.org/specification)** (the open format other agents
  read): `plugin.json`, `mcp.json` and `skills/`

The skills follow the open [Agent Skills](https://agentskills.io) format, so both packages share
the same skill.

## controlla

The Controlla Voice connector, ready to use from your agent. Point it at an audio file on your
computer and ask for what you want. It uploads the file, runs the job on Controlla and saves the
results in a folder next to the original.

> *"Swap the vocal in ~/Music/demo.wav into a soulful female voice."*
>
> *"Split this song into vocals, drums and bass."*
>
> *"Make me an afro R&B song about leaving the city, then give me the MIDI."*

It can swap a vocal into one of your voices or the public library (or into the voice from another
recording), split stems, generate songs from a prompt or lyrics, remix a track in a new style,
clone a song's drum kit, transcribe a song to MIDI, and train your own voice.

### Install in Claude Code

Run this in Claude Code (version 2.1.275 or later):

```
/plugin install controlla --marketplace Controlla-Inc/ai-agent-plugins
```

On an older Claude Code, run these two commands **one at a time**:

```
/plugin marketplace add Controlla-Inc/ai-agent-plugins
```

```
/plugin install controlla@controlla
```

Then sign in: run `/mcp`, pick the Controlla server, choose **Authenticate** and sign in to
Controlla in your browser. There's no API key to copy.

If you already added the connector by hand (`claude mcp add … controlla …`), remove it with
`claude mcp remove controlla` so you don't see every tool twice. The `ableton` plugin already
includes this connector, so you don't need both.

### Install in other agents

Add the `controlla/` folder as an Agent Plugins plugin, the way your agent installs them. It
registers the connector (`https://api.controlla.xyz/mcp`), which signs in on first use.

### You need

- A paid [Controlla Voice](https://voice.controlla.xyz) plan. Jobs spend your credits (song to MIDI
  is free); the agent checks your balance and tells you the cost before bigger jobs.
- `curl` (already on macOS and most Linux systems). `ffmpeg` only if you want to use formats other
  than mp3, wav, ogg, flac, m4a or webm.

Privacy: [voice.controlla.xyz/legal/privacy](https://voice.controlla.xyz/legal/privacy)

## ableton

Ask your agent for a song (or give it one) and it builds a ~70%-finished, editable **Ableton Live**
session. It generates the song with Controlla, splits stems, transcribes the parts to MIDI on your
own instruments, clones the drum kit into a Drum Rack, lines everything up on the grid, puts the
original stems underneath as muted references, and does a first mix. Using Logic Pro instead? It
exports the same draft as a MIDI file, aligned stems, the drum kit and a README.

> *"Make me a trap soul song with dreamy vocals, use my AI voice, and build it in Ableton."*

### Score a video (music to movie)

The same plugin also scores a video clip. Give your agent a trailer, scene or edit and it reads
the cuts, picks a tempo where the big moments land on a bar line, generates an original song
with Controlla, then rebuilds it in Ableton **under the picture**: trailer drums on the cuts,
strings with expression automation, and designed sound FX (impacts, braams, risers, whooshes,
sub drops) placed on the frame. You get the video on the timeline plus stems, MIDI and a drum
kit you can edit.

> *"Here's my trailer clip. Score it in Ableton with big cinematic drums that hit every cut."*

Needs `ffmpeg` too (`brew install ffmpeg`). If you set up the plugin before this skill was
added, update it and run `/ableton:setup` again, then quit and reopen Live.

### Install in Claude Code

Run this in Claude Code (version 2.1.275 or later):

```
/plugin install ableton --marketplace Controlla-Inc/ai-agent-plugins
```

On an older Claude Code, run these two commands **one at a time**:

```
/plugin marketplace add Controlla-Inc/ai-agent-plugins
```

```
/plugin install ableton@controlla
```

Then run the one-time setup:

```
/ableton:setup
```

### Install in other agents

Add the `ableton/` folder as an Agent Plugins plugin, the way your agent installs them. Then ask the
agent to run the one-time setup, which is the same script `/ableton:setup` runs. Run it from a
clone of this repository (for example `git clone https://github.com/Controlla-Inc/ai-agent-plugins`,
then `cd ai-agent-plugins`):

```bash
bash ableton/skills/song-to-session/connector/install.sh
bash ableton/skills/song-to-session/connector/install.sh --check
```

### You need

- Ableton Live 12.0.5 or newer (Standard or Suite), on macOS
- A paid [Controlla Voice](https://voice.controlla.xyz) plan. The Controlla connector signs in on
  first use and spends your credits.
- `git` and [`uv`](https://docs.astral.sh/uv/). In Claude Code, `/ableton:setup` helps install `uv`.
- Optional: [Claude in Chrome](https://claude.com/chrome), signed in to voice.controlla.xyz. It's
  only a fallback if the connector's Song to MIDI step misbehaves.

### What gets installed

- The plugin registers two connectors: **Controlla** (`https://api.controlla.xyz/mcp`) and
  **AbletonMCP**.
- Setup downloads the community [AbletonMCP](https://github.com/ahujasid/ableton-mcp) connector
  (MIT), pinned to a reviewed commit with a small patch (mixer, meters, safer device loading). It
  copies the Remote Script into your Ableton User Library and creates a Python environment for the
  analysis scripts. AbletonMCP's telemetry and dataset uploads are switched off.

After setup, restart your agent, quit and reopen Live, and pick **AbletonMCP** under
Settings → Tempo & MIDI → Control Surface (on older Live versions the page is called "Link, Tempo & MIDI").

### Upgrading from `ai-song-to-ableton`

This plugin used to be called `ai-song-to-ableton`, with the setup command `/setup-ableton`. To
switch in Claude Code, run these one at a time:

```
/plugin uninstall ai-song-to-ableton@controlla
```

```
/plugin marketplace update controlla
```

```
/plugin install ableton@controlla
```

You don't need to run setup again: the connector and the analysis
environment stay where they are.

## logic (ChatGPT)

A skill for **ChatGPT** that generates (or takes) a Controlla song and rebuilds it as an editable
**Logic Pro** session: aligned stems underneath, simplified held MIDI parts on basic stock
instruments, and the regenerated drum kit played by MIDI in Drum Machine Designer.

**[Download the skill (zip)](https://github.com/Controlla-Inc/ai-agent-plugins/raw/main/logic/rebuild-controlla-song-in-logic.zip)**
· [browse the files](logic/skills/rebuild-controlla-song-in-logic)

> *"Can you make me a song using the Controlla Voice MCP, afro r&b, male dreamy vocals, get back the
> stems, MIDI parts and a drum kit clone, and rebuild the song in Logic Pro ready to hand off to me."*

### You need

- The **ChatGPT desktop app** on macOS (the browser version can't control Logic).
- The Controlla connector added as a custom MCP server: `https://api.controlla.xyz/mcp`. It signs in
  on first use and spends your [Controlla Voice](https://voice.controlla.xyz) credits.
- Full computer access switched on in ChatGPT's settings. Logic Pro has no MCP connector, so ChatGPT
  operates Logic through the computer.
- Logic Pro, and Python 3 for the alignment and MIDI scripts in `scripts/`.

Add the skill to ChatGPT from the zip, then ask for a song as in the example above.
