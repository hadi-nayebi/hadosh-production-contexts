# Section Zero: deliverable contract (architecture)

Last updated: 2026-12-14 EST. Applies to every team making a version of Section Zero. This is the "deliverable architecture" file: it says what artifact you must hand over, not how to write it.

The story is shared. How you build is yours, with one floor: the **L0 contract** below. Every version is checked against it the same way.

## L0: required for every version

### A. The three-way split (mandatory, set by Hadi Nayebi)

Every version is **video as code**, made of exactly three parts:

1. **A video-agnostic compiler.** A reusable HTML/JS player that contains **zero Section Zero logic**. It knows generic things only: scenes and beats, layer types, a camera rig, timing and easing, an audio graph, 3D model loading. Nothing in it names a boat, a beat or a line of this film. It could play a different film from a different JSON.
2. **A declarative JSON layer.** Every creative and timing decision lives here: what appears, where, when, how it moves, camera moves, labels, styling, voice and music placement, mix. The JSON points at files in `assets/`. **If it is not in the JSON, it does not exist.**
3. **An `assets/` directory.** Every binary the film uses (stills, transparent PNG or video sequences, exported 3D models such as GLB, voice takes, music, sound) sits at the exact path the JSON references.

**Edit rule.** Every change to the video is made in exactly one of two ways: edit the JSON, or replace or re-render an asset. Never film-specific code in the compiler, never Python/OpenCV or other pixel patches on rendered frames, never a hand-edited MP4.

**Capture rule.** The final MP4 is a headless capture of the player playing the JSON with its assets. Nothing is added after capture.

**Public and complete.** The finished branch is published (it is linked in the video's YouTube description) so viewers can run or fork it with their own agents. It must build and play end to end from a clean checkout. So the final deliverable branch contains every asset. Heavy media may be staged elsewhere while you work, but it is in the branch at delivery, and the manifest (B5 below) pins it.

**Schema freedom.** Each team designs its own JSON schema and its own compiler, as long as the split above holds. Our format and validator are an optional reference (see L1), not a requirement.

### B. Structure every version keeps

1. **Beats keep their IDs and order.** Use the beat IDs and order in [TRANSCRIPT_LOCKED_ALL.md](TRANSCRIPT_LOCKED_ALL.md). A beat split across a unit boundary (s1/s2) keeps both halves. New beats you add get point IDs (for example B035.2) and never reuse an existing ID.
   - **Warning: beat IDs are not in numeric order everywhere.** Playback order is the order of lines in TRANSCRIPT_LOCKED_ALL.md, never a sort of the IDs. Out-of-order stretches: Unit 7 (B071 → B076 → B073 → B075.1 → B072 → B078 → B081 → B082 → B079) and Unit 10 (B094 → B094.3 → B094.2 → B088 … B088.7 → B094.1). Sorting IDs, numerically or as text, scrambles both units. Keep an explicit ordered list.
2. **Narration is the locked text.** Every spoken line matches its locked line word for word, unless it is a marked proposal for a weakest part (see [README.md](README.md#weakest-parts)).
3. **Timing is derived, never stored as drifting copies.** A beat's length comes from what is inside it: its voice take plus lead-in and tail, or a hold length for a silent beat, or a source window for a picture-only beat. Pauses are values on the beat before them. Film time for a beat is the sum of the beats before it. Do not store absolute film seconds in more than one place.
4. **Each beat is a closed compartment.** Everything that belongs to a beat (voice, picture, captions, emphasis) is timed from the start of that beat. Anything that spans beats (music, a camera move across a cut) is anchored to beat IDs plus an offset, not to absolute seconds. Every voice mode or variant puts its first spoken word on the same beat-local moment.
5. **Assets resolve and are pinned.** Every image, clip, sound and model is referenced by path, and a manifest lists each file with its SHA-256.
6. **Capture is deterministic.** The same project files render the same frames and sound every time.
7. **Variants rejoin cleanly.** If you keep alternative versions of a stretch (A/B), each says which beat it leaves from and which beat it rejoins at, and the default plays when nobody chooses.
8. **Provenance.** Each beat points back to the locked line it comes from. A visual added to serve a story point says which point.

A version passes L0 when a checker can confirm A, B1 to B8 and C from the project files and the captured file alone. Simple checks: open the compiler and find no film-specific names; change one JSON value and see only that change; remove one asset and see the manifest check fail.

### C. Technical delivery floor

- **Frame rate:** 30 fps (the rate our reference player renders at).
- **Resolution and aspect:** 16:9, at 1920×1080 or 1280×720.
- **Colour:** sRGB.
- **Loudness:** −14 LUFS integrated (ITU-R BS.1770 / EBU R128 measurement), true peak at or below −1.0 dBTP.

## L1: our reference format (optional)

The Muse team (Ravi and Noema) stores beats as compartments exactly as B3 and B4 describe, with a validator that refuses absolute film seconds below the root, overlapping narration, and layers that outlive their beat. You may adopt this format and its validator, or bring your own and pass L0.

## Not part of the contract

Style, look, 3D, camera, motion design, colour, music, sound design, caption style and exact pacing above the floor in [FEEL_AND_PACING.md](FEEL_AND_PACING.md). Those are where versions are meant to differ.
