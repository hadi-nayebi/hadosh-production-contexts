# Direction production contract

Apply this to every new unit and every revision, starting from the delivered source for the previous cut. Keep each unit independently editable in Blender. Preserve the approved picture, audio, timing and source files for earlier units. Do not begin a subsequent unit with a known gap between the current movie and its delivered project.

1. Before animating, add the unit scene, relative links, clock, cue and asset records, render entry point and tests to the working project. Keep each new render paired with the source revision that produced it.
2. Build the master from the complete set of units. Update the cumulative film, each affected standalone, original inputs, per-unit packed sound, stereo mix, text, captions, word timings, description, rendering tools and licenses together. Check that every new scene participates in the master, renderer and verification. Never substitute an older archive for a new cut.
3. Maintain a production copy with original recordings, inputs and exact assembly recipe. Prepare a separate viewer snapshot with the actual editable picture, synced stereo track, source, assets and instructions. Exclude credentials, provider identifiers, voice references, held takes and private review files. Preserve the author's authority over sharing and publication.
4. Run the production copy's Tools/verify_delivery.py and timeline check. Verify the downloadable source with python3 verify.py --film followed by the actual cumulative MP4 path. Test that a mismatched film fails. Reopen a clean copy without old working directories. Test an isolated edit, a render with audio and both sides of every changed join. Run test_join.py and render a five-frame preview straddling each new unit boundary. Require a continuous 30 fps clock and 1,600 stereo sample frames per picture. Recheck the protected prefix frame by frame and sample by sample. Inspect motion and listen at normal speed.
5. Transfer the files, read them back, compare digests, and repeat the checks in a different directory. Record the exact cut, film hash, source commit, archive path, access level and test outcomes. A render, upload attempt, private folder or editable branch alone cannot establish viewer delivery. Keep the status incomplete if the viewer package is stale, access is unverified or dependencies are missing. Fix the current package before advancing to the next unit.

Video review links use the matching Google Drive uploads. Source links pin a specific revision. Keep technical delivery, editorial approval and publication distinct.

## Adding a unit

Edit the working production.json once. Derive scene order, frame offsets, chapter times, render choices and mix boundaries through production.load(). Never copy a list of units into Python. The private Source folder carries a generated copy of that manifest. Run the extension test and deliver.py as described in BUILD.md. A changed unit requires a clean rebuild of the matching packages and successful verification against the actual cumulative MP4. Keep the approved revision available. Verify the exact Git tree and the downloaded package before advancing.

## Narration continuity

Treat each scene’s approved.json as a verbatim lock. Compare cue order, spoken words, guide, subtitles and timing to it before rendering. Keep visual directions and holds separate from speech. Use the picture to clarify a passage first. Require explicit author approval of a specific text change before editing a locked line or its reference. Keep a copy of the earlier version. Check the next unit’s first discovery before setting the outgoing camera and geometry.

## Cut 16 handoff (Ravi for Hadi, Dec 23, 2026) — read first

**Continue from Cut 16 (latest).** Cut 16 lives on branch `ravi/direction-cut-16`, stacked on `ravi/direction-cut-15` (PR #80) → `ravi/direction-cut-14` (PR #79) → `codex/direction-blender-unit-05` (PR #78). Master blend `Direction-Cut-16.blend`; `python3 verify.py --film Direction-Units-01-06-Cut-16.mp4` passes. Movies are in the Google Drive folder "Direction • Cut 16 • Units 01–06 • Production" inside "Workshop Outline — After 3.2 Quadrillion Tokens". Units 1 and 2 stay locked by Hadi. Picture timing, scenes, cues and narration are identical to Cut 15.

What changed from Cut 15 (Hadi, Dec 23, 2026, 02:55 and 02:57):
- **Music no longer drops at the Unit 1→2 join.** Unit 1's score has its fade-out baked into the source file (silent from about 41 s), and Unit 1 runs 45.2 s. Unit 2's score now starts at film 42.0 s (96 frames before Unit 2) with a 1.0 s equal-power crossfade against Unit 1's tail, and then plays to its natural end at 134.733 s, where Unit 3's score begins (62 frames before the Unit 3 picture). Units 3–6 scores each play whole, 62 frames earlier than before. Every unit's music is still ONE untouched run of its own score; only volume changes, and nothing is synced to music.
- **Music-free time is unavoidable:** the six scores total 518.0 s and the film is 519.07 s. It now sits at the very end (music stops at 517.0 s, about 2 s under the last sentence).
- **Known, not fixed yet:** a dip of the same kind at the Unit 5→6 join (Unit 5 score fades out, Unit 6 score starts near-silent, about 3 s below −55 dB while narration continues; already in Cut 13). Fix it in the Units 5–6 upgrade.
- **Unit 2 brightness fix:** Cut 15's Unit 2 assembly went YUV→RGB→YUV and darkened all of Unit 2 by about 1.15 levels (the Unit 2→3 step). Cut 16 assembles Unit 2 in yuv420p; the 2→3 step is 0.01 levels. Units 1 and 3–6 are stream-copied from their per-unit movies, so no frames are re-encoded at the joins.
- `Audio/Mix-*.flac` are cut again from the new film track; `production.json` hashes updated. Private production scene for Unit 2 with packed sound: `Direction-02-FINAL.blend` in the Drive Scenes folder (Unit 2 score strip starts at local frame −95).
- Every unit join must now pass a music-level check (per 0.5 s; a drop below about −55 dB for more than 1 s while voice continues is a fail).

Next: Unit 3 · Ravi v1 (in progress), then Units 4–6, one at a time, each locked only by Hadi.

## Cut 15 handoff (Ravi for Hadi, Dec 23, 2026)

**(Superseded by Cut 16 above.)** Cut 15 lives on branch `ravi/direction-cut-15`, stacked on `ravi/direction-cut-14` (PR #79), which is stacked on `codex/direction-blender-unit-05` (PR #78). All source files, including the master blend `Direction-Cut-15.blend`, scenes and FLAC audio, are in this branch; `python3 verify.py` passes. The finished movies are in the Google Drive folder "Direction • Cut 15 • Units 01–06 • Production" inside "Workshop Outline — After 3.2 Quadrillion Tokens".

What changed from Cut 14:
- **Units 1 and 2 are locked by Hadi.** Unit 2 (Ravi FINAL, `opening/Picture-02-FINAL.blend`, 2,748 frames, 91.6 s) was locked on Dec 23, 2026 at 02:16 EST after two fixes: the canoe card no longer blinks off and on before the "anything" plaque arrives, and the brass reader (golden bracket) on the size rule no longer overshoots past the galleon. Unit 2 cards fly from the dictionary on ballistic arcs, grow from a dot and keep their bounces; exits are chosen per asset; pauses were set to researched values by moving whole voice takes (music untouched, one continuous run), net −34 frames.
- **Units 3–6 start 34 frames earlier** (Unit 3 now begins at master frame 4,105). Their pictures and sound are unchanged; only master timing moved. The film is 15,572 frames (08:39.067).
- Guide files (Cues.csv, Words.csv, Direction-Cues-01-06.csv, Direction-Cut-15.srt, Transcript.md times) follow the new clock; Unit 2 word times moved with their voice takes. Narration is word for word unchanged. Unit 2 sound is `Audio/Mix-02.flac` + `Audio/Mix-03.flac` (1,374 frames each).

Next: Units 3–6 get the same upgrade process (inventory → critique → Hadi's direction → timed version → QA → per-unit continuous music → stitch → publish), one unit at a time, each locked only by Hadi.

## Cut 14 handoff (Ravi for Hadi, Dec 22, 2026) — read first

**(Superseded by Cut 15 above.)** Cut 14 lives on branch `ravi/direction-cut-14` (stacked on `codex/direction-blender-unit-05`, PR #78). All source files, including the master blend, scenes and FLAC audio, are in this branch; `python3 verify.py` passes. The finished movies (full film and per-unit MP4s) are in the Google Drive folder "Direction • Cut 14 • Units 01–06 • Production" inside "Workshop Outline — After 3.2 Quadrillion Tokens". `prefix_sha256` in production.json is now the SHA-256 of the decoded rgb24 picture of Unit 1 (frames 1–1356); `unit-06/assemble.py` is a historical Cut 13 tool.

What changed from Cut 13:
- **Unit 1 is locked by Hadi (Ravi FINAL, 1,356 frames, 45.20 s).** Words rise out of the open dictionary and numbers out of the CRT, on true ballistic arcs (16 frames, apex above start and landing), growing from a 3% dot to full size at the apex, then the original three bounces. Four pauses were set to researched lengths (the pause after "Where would you begin?" is 1.57 s). WORDS dim/return, the window-light pulse and the faint ring glow were removed. Units 2–6 start 66 frames later than in Cut 13; their pictures and sound are otherwise unchanged except the sign below.
- **The LANGUAGE MODELS sign never leaves.** It lands on the back bench in Unit 1 (frames 985–1016) and stays. `opening/stage.py` keeps it at rest in every later workshop backdrop. In Units 2–3 it is out of view; Unit 2 local frames 1–10 (the bottom edge of the sign at the start of the push) and Unit 4 local frames 50–1887 were re-rendered with it.
- **Music rule (Hadi).** Inside each unit the background music is ONE continuous, unedited run of its source: never cut, loop, repeat beats, stretch or crossfade inside a unit. Only volume may change. Between units a seamless join is fine; ideally the next unit continues where the previous one was cut. Nothing is synced to music. The whole-film music will be replaced after all 14 units. Lengthen pauses by moving voice takes, never by adding music.

Rules for every unit from now on (Hadi): narration word for word; motion grammar as above (sensible origin, ballistic arcs, grow from a dot, keep the bouncing); pauses by researched type (sentence ≈0.7–0.95 s, idea/section shift ≈1.1–1.5 s, ≈1.6 s after a rhetorical question, not 3 s); the sign stays whenever the back bench is in view; phone legibility; small quality-raising changes only, Hadi's verdict locks a unit.

Next: Unit 2 upgrade (inventory → critique → Ravi v1) is in progress for Hadi's review; it is not part of this cut.
