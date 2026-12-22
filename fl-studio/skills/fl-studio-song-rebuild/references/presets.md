# Choosing a Serum starting point

For reference matches, first consider a few installed presets alongside an Init baseline. Use Init immediately for a straightforward sub or when the existing patch is already close. Record the time spent browsing and editing before claiming a speed improvement.

## Find candidates

Check the actual preset root in Serum. For a trusted local Serum 2 library with Python 3.12, zstandard and cbor2 installed, run from the skill folder

    python scripts/serum_catalog.py "/Library/Audio/Presets/Xfer Records/Serum 2 Presets/Presets" local-index.json

Keep this index project-local. The reader is version-dependent. It extracts names, relative folders, tags and explicit Env 1 attack/release in ms plus stored Filter 1 type when available. Missing values can be defaults, partial data or unsupported settings. They do not imply a zero setting. Metadata never confirms sound, active routing or licensing. Scan only installed libraries. Omit third-party patches and embedded resources from distributed skill updates.

Shortlist up to three sounds whose source, note shape and timbre fit. Try one close match, a simpler patch and a contrasting option. Use [Serum browser previews](https://support.xferrecords.com/article/52-serum-2-preset-previews) for screening only. Custom and fallback preview phrases differ. Load each candidate in Serum on an isolated channel, match the sounding octave and play the exact same MIDI with effects initially reduced. Match levels and compare solo, in the mix, in mono and over small speakers. Capture the unchanged preset name and path, macros and changes. Save a new user patch under a distinct name.

If the host rejects a .SerumPreset, open it in Serum's own browser. A VST3 host preset and a Serum browser preset are different formats. Do not rename one as the other. An external host rejected a browser patch during testing. Never report a shortlist as auditioned, or a host preset as native recall.

## Audition prompts

These examples are from one Serum 2 factory library. Substitute available sounds by role. The settings are starting hypotheses. Fit timing and tone by ear.

| Role | Suggested candidates | First adjustment |
| --- | --- | --- |
| Electronic bass | Deep House Pillow, Club - Muted, Bent Woofer | Loop with kick. Set note ends and envelope release before sidechain. Keep fundamental centred and check harmonic audibility on small speakers. |
| Afrobeats bass | Electric Bass - Deep Groover, Fretless Bass, INST Palm Mute Pluck | Match pickups and rests against kick and percussion. Vary velocity and articulation before processing. Compare real bass or multisamples when finger noise matters. |
| Pop bass | Dual MG Bass, Analog Classics 2, Sub Amplitude | Test under the vocal. Use brief filter motion for definition and leave the sustained tone darker. |
| R&B bass | Sub Sustain - mids, Lately Bass 2025, Sub Sustain - Low | Compare held roots and octave responses. Set glide only for intentional overlaps. Preserve note endings and check whether warmth comes from harmonics or the fundamental. |
| Keys | Gentle DX Synth Keys, Lo-Fi Tremolo EP, Dream Keys | Test soft and hard voicings. Shorten the bright transient or FM envelope first, then check chord overlap and tremolo depth. |
| Pads | Analog Soft Cotton, Analog Silk Sweep, Airy Chant | Shape attack to rise around vocals. Compare a single slow movement of filter or wavetable position before adding more voices or reverb. |
| Ambient | Fictional Ambience, Memories of Etheric Lights, Hybrid Colors | Sustain eight bars and let two empty bars ring. Separate release from delay, reverb and evolving texture. Control low-frequency buildup. |
| Pluck | Autumn Pluck, Dark Room, Sublime Spark | Shorten decay with delay muted, then restore a filtered echo where the reference needs it. |

For an MG Low 18 bass with a short release, try Dual MG Bass first. Its stored filter type was MgL18 with an 81 ms release. Check the patch before applying any values. Choose the best audible match, including the custom baseline. If all three need different oscillators and routing, switch to a simple custom patch. Compare edits one group at a time and log which variant won on which passage.

## Listening and learning sources

- [r/Serum discussion on reverse engineering](https://www.reddit.com/r/serum/comments/190m0au/) and [learning Serum](https://www.reddit.com/r/serum/comments/1kvqujd/). Keep one instance unchanged while isolating sections in another.
- [Splice genre bass writing](https://splice.com/blog/how-to-make-basslines/) and [Native Instruments with Stefan Guy](https://blog.native-instruments.com/watch-how-to-build-afrobeats-with-stefan-guy/). Study the rhythmic role first.
- [Serum R&B bass lesson](https://www.youtube.com/watch?v=r43COAwBFQM), [tech house bass walkthrough](https://mysticalankar.com/blogs/blog/how-to-create-a-tech-house-bass-sound-in-xfer-serum) and [pop pluck walkthrough](https://mysticalankar.com/blogs/blog/pop-edm-pluck-synth-serum-tutorial-sound-design).
- [FM keys discussion](https://www.reddit.com/r/synthrecipes/comments/1eauk3d/), [Serum synth keys tutorial](https://www.youtube.com/watch?v=6ZhiepNv-NQ), [Serum modulation lesson](https://sleepfreaks-dtm.com/en/softsynth/xfer-records-serum-1/) and [ambient sound design discussion](https://www.reddit.com/r/sounddesign/comments/1dmurmz/). Treat community recipes as hypotheses to audition.
