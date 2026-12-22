# Expand a tested hook to the full song

Preserve the working hook project. Build a separate version. Reuse the verified routes and instrument states. Keep song-specific sources and renders outside the skill.

## Timing and performance

- Record the source pickup, aligned downbeat and session offset separately. A raw split can have a slightly different offset from the original mix. Cross-correlate matching vocal passages against aligned stems and verify the beginning, middle and end. For a one-bar count-in in 4/4, pad the raw split by round(4 × 60 × sample rate / BPM) minus its measured downbeat offset in frames. Shift bar labels accordingly.
- Retain human timing when converting PPQ. Round absolute note starts and ends independently. Check lead-ins, boundary notes, the last fill and tail. Keep the verified hook intact. Use the actual performance for other sections.
- Compare isolated bass energy and pitch with MIDI by bar. Drum leakage can generate hundreds of false notes in a quiet breakdown. Check rests by ear, distinguish harmonics from roots and preserve intentional octave responses. Inspect sustained passages separately from short stabs.
- Render the whole MIDI in one pass per synth for continuous envelopes. Balance against the confirmed hook, then inspect loud sections and quiet sections independently. Check printed tracks for stale plugin notes before the first MIDI event. Preserve real pickups and effect tails. Document printed effects shared between parts.

## Delivery checks

For the same paired layout as the chorus, run scripts/check_chorus.py with the full project bar count including count-in and tail. Check sampler WAV lengths, sample rates and active FPC paths separately. Make sure the preview and reference are absent from the live routing. Compare the sparse intro, hook entrance, a transition, final high-energy passage and outro. Offer short matched excerpts in the same order each time, original first.

A full-length sample triggered at the beginning may be silent when playback starts mid-song. Start at bar 1 for the first test. For reliable seeking use native Playlist audio clips and mute the corresponding triggers when converting. Keep PAT audition and SONG edits separate. Supply aligned fallback prints and test the archive before delivery. Confirm actual full-song playback, seeking and moved-folder recall separately.

## Full-song playback evidence

User confirmed full-song playback of the 87-bar FL Studio 26.2.3 build using the paired layout with FPC, two Serum 2 instruments and seven long sample triggers. Keep this validated version unchanged. Mid-song seeking, transferred projects and subsequent mix revisions need independent checks.
