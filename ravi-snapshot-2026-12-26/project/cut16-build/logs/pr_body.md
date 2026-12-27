**Cut 16: start from here.** Stacked on #80 (`ravi/direction-cut-15`) → #79 → #78. Built by Ravi for Hadi on Dec 23, 2026. Units 1 and 2 stay locked by Hadi. Picture timing, scenes, cues and narration are identical to Cut 15; this cut changes sound and encode only.

## What changed from Cut 15
- **The background music no longer drops at the Unit 1→2 join** (Hadi, Dec 23 02:55). Unit 1's score has its fade-out baked into the source file (near silence from about 41 s) and Unit 1 runs 45.2 s, so Cut 15 had about 4 s with almost no music before Unit 2's score started.
  - Unit 2's score now enters at film 42.0 s (96 frames before Unit 2) with a 1.0 s equal-power crossfade against Unit 1's tail, and plays to its natural end at 134.733 s. Unit 3's score begins there, 62 frames before the Unit 3 picture, as in Cut 13's score-to-score handoffs. Units 3–6 scores each play whole, 62 frames earlier.
  - Each unit's music is still **one untouched run of its own score** (sample-exact; volume only). Nothing is synced to music.
  - The six scores total 518.0 s against a 519.07 s film, so some music-free time is unavoidable without repeating music. It now sits at the very end: music stops at 517.0 s, about 2 s under the last sentence.
- **Unit 2 brightness restored** (Hadi, Dec 23 02:57, "smooth the join"). Cut 15's Unit 2 assembly went YUV→RGB→YUV and darkened all of Unit 2 by about 1.15 levels, which showed as a step at the Unit 2→3 join. Cut 16 assembles Unit 2 in yuv420p; the 2→3 step is now 0.01 levels (Cut 14: 0.07). Units 1 and 3–6 are stream-copied from their per-unit movies, so there are no re-encoded join frames.
- `Audio/Mix-01…13.flac` cut again from the new film track; `production.json` (pcm/film/prefix hashes), master `Direction-Cut-16.blend` (replaces `Direction-Cut-15.blend`), `Guide/Direction-Cut-16.srt` (renamed), README, Transcript link, AGENTS.md handoff, SHA256SUMS.
- A self-contained Unit 2 production scene with packed sound, `Direction-02-FINAL.blend` (picture FINAL + Unit 2 score strip from local frame −95, 13 voice takes, Unit 3 score head), is in the Drive Scenes folder.

## Known, not fixed here
- A dip of the same kind at the **Unit 5→6 join** (Unit 5's score fades out on its own, Unit 6's starts near-silent; about 3 s below −55 dB while narration continues). It has been there since Cut 13. Fixing it now would push the film-end silence to about 4.5 s, so it is left for the Units 5–6 upgrade.

## Checks
- `python3 verify.py --film Direction-Units-01-06-Cut-16.mp4`: verified 217 files, 6 scenes, 73 cues, 15,572 frames and 24,915,200 stereo samples. `python3 test_join.py`: passed.
- Picture: all 15,572 decoded frames match their per-unit sources exactly (0 mismatches).
- Music level per 0.5 s at every join: 1→2 low −58 dB for 1 s (was about 4 s near silence); 2→3 −47; 3→4 −45; 4→5 −59.5 for 1 s (Unit 5's own quiet start); 5→6 −77 for 3 s (known, above). Loudness −14.6 LUFS, true peak −1.7 dBTP.
- Unit 1 audio before 42.0 s is identical to the locked Unit 1 FINAL mix; Unit 2 voice identical to the FINAL takes.
- The film is in Google Drive: "Direction • Cut 16 • Units 01–06 • Production". 103,353,332 bytes, SHA-256 `cdb9d923cdc6eb9f8a1bf7dee9a175ba611bfdade5a794252063629a6cbc4a93`. It is over 100 MB, so it is not in Git.

Next: Unit 3 · Ravi v1 (in progress), then Units 4–6, one at a time.
