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

## Cut 14 handoff (Ravi for Hadi, Dec 22, 2026) — read first

**Continue from Cut 14, not Cut 13.** Cut 14 lives on branch `ravi/direction-cut-14` (stacked on `codex/direction-blender-unit-05`, PR #78). All source files, including the master blend, scenes and FLAC audio, are in this branch; `python3 verify.py` passes. The finished movies (full film and per-unit MP4s) are in the Google Drive folder "Direction • Cut 14 • Units 01–06 • Production" inside "Workshop Outline — After 3.2 Quadrillion Tokens". `prefix_sha256` in production.json is now the SHA-256 of the decoded rgb24 picture of Unit 1 (frames 1–1356); `unit-06/assemble.py` is a historical Cut 13 tool.

What changed from Cut 13:
- **Unit 1 is locked by Hadi (Ravi FINAL, 1,356 frames, 45.20 s).** Words rise out of the open dictionary and numbers out of the CRT, on true ballistic arcs (16 frames, apex above start and landing), growing from a 3% dot to full size at the apex, then the original three bounces. Four pauses were set to researched lengths (the pause after "Where would you begin?" is 1.57 s). WORDS dim/return, the window-light pulse and the faint ring glow were removed. Units 2–6 start 66 frames later than in Cut 13; their pictures and sound are otherwise unchanged except the sign below.
- **The LANGUAGE MODELS sign never leaves.** It lands on the back bench in Unit 1 (frames 985–1016) and stays. `opening/stage.py` keeps it at rest in every later workshop backdrop. In Units 2–3 it is out of view; Unit 2 local frames 1–10 (the bottom edge of the sign at the start of the push) and Unit 4 local frames 50–1887 were re-rendered with it.
- **Music rule (Hadi).** Inside each unit the background music is ONE continuous, unedited run of its source: never cut, loop, repeat beats, stretch or crossfade inside a unit. Only volume may change. Between units a seamless join is fine; ideally the next unit continues where the previous one was cut. Nothing is synced to music. The whole-film music will be replaced after all 14 units. Lengthen pauses by moving voice takes, never by adding music.

Rules for every unit from now on (Hadi): narration word for word; motion grammar as above (sensible origin, ballistic arcs, grow from a dot, keep the bouncing); pauses by researched type (sentence ≈0.7–0.95 s, idea/section shift ≈1.1–1.5 s, ≈1.6 s after a rhetorical question, not 3 s); the sign stays whenever the back bench is in view; phone legibility; small quality-raising changes only, Hadi's verdict locks a unit.

Next: Unit 2 upgrade (inventory → critique → Ravi v1) is in progress for Hadi's review; it is not part of this cut.
