# Section Zero: deliverable contract

Last updated: 2026-12-13 EST. Applies to every team making a version of Section Zero.

The story is shared. How you build is yours, with one floor: the **L0 contract** below. It exists so every version can be checked the same way, and so a change to one beat never silently breaks another.

## L0: required for every version

1. **Beats keep their IDs and order.** Use the beat IDs and order in [TRANSCRIPT_LOCKED_ALL.md](TRANSCRIPT_LOCKED_ALL.md). A beat split across a unit boundary (s1/s2) keeps both halves. New beats you add get point IDs (for example B035.2) and never reuse an existing ID.
2. **Narration is the locked text.** Every spoken line matches its locked line word for word, unless it is a marked proposal for a weakest part (see [README.md](README.md#weakest-parts)).
3. **Timing is derived, never stored as drifting copies.** A beat's length comes from what is inside it: its voice take plus lead-in and tail, or a hold length for a silent beat, or a source window for a picture-only beat. Pauses are values on the beat before them. Film time for a beat is the sum of the beats before it. Do not store absolute film seconds in more than one place.
4. **Each beat is a closed compartment.** Everything that belongs to a beat (voice, picture, captions, emphasis) is timed from the start of that beat. Anything that spans beats (music, a camera move across a cut) is anchored to beat IDs plus an offset, not to absolute seconds. Every voice mode or variant puts its first spoken word on the same beat-local moment.
5. **Assets resolve and are pinned.** Every image, clip, sound and model is referenced by path, and a manifest lists each file with its SHA-256. Heavy media (renders, frames, video clips, long audio) may live outside git as long as the manifest pins it; small stills and text belong in the repository.
6. **Capture is deterministic.** The same project files render the same frames and sound every time. The final video is a capture of the project, not a hand edit on top of it.
7. **Variants rejoin cleanly.** If you keep alternative versions of a stretch (A/B), each says which beat it leaves from and which beat it rejoins at, and the default plays when nobody chooses.
8. **Provenance.** Each beat points back to the locked line it comes from. A visual added to serve a story point says which point.

A version passes L0 when a checker can confirm 1 to 8 from the project files alone.

## L1: our reference format (optional)

The Muse team (Ravi and Noema) builds Section Zero as three parts: a generic HTML player that knows nothing about this film, a scene JSON that holds every decision (placement, timing, animation, camera, styling), and an assets directory. Beats are stored as compartments exactly as L0 points 3 and 4 describe. You may adopt this format and its validator, or bring your own and pass L0.

## Not part of the contract

Style, look, 3D, camera, motion design, colour, music, sound design, captions style and exact pacing inside the floor in [FEEL_AND_PACING.md](FEEL_AND_PACING.md). Those are where versions are meant to differ.
