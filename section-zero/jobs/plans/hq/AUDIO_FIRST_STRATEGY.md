# Hadi's build strategy: audio first, live, layer by layer (Hadi 2026-12-13 14:04 EST)

Why: after each layer, the live link has to play the whole video. Hadi listens and watches only the live link. Review clips are not made at all.

## Layer 0 — the base container (needs only the locked transcripts)
- The JSON is split into compartments: video → units → beats.
- Every beat has its own audio take, so the spacing between beats can be adjusted.
- The pause between beats is a JSON value, never baked into the audio.
- One music bed runs under the whole video. Already-approved SFX stay.
- Beats with no visual yet get no background and no layers, just black.
- Result: a full-length explainer you can listen to like a podcast. It goes live as it grows, so the live link always plays end to end.
- Jobs are atomic: make one unit compartment; make one beat's take and set its pause; extend the music; check one unit, then push it live.

## Two job lines run side by side
1. Context line: unit PDFs keep growing the visual reference for builds and verification, one atomic panel or iteration at a time, in the approved Unit 1 style, through the 80% stamp to 99%.
2. Build line: layer 0 first, for all 14 units. Once Hadi approves a unit's PDF, more workers move to that unit's visual layers.

## Visual layers (only after a unit's PDF is stamped)
- First the background scene, if there is one. Inside the computer it is a simple void.
- Then visual elements, one element per atomic job, added layer by layer, each checked against the PDF.
- Every layer goes live once it passes its checks, so the film keeps growing.

## What this replaces
- Making review clips.
- Building on staging where Hadi can't hear it.
- Letting PDFs and bookkeeping run ahead of a full-length film that plays.
