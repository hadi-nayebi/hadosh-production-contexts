# Verdict U4-UNIT-SR5 — PASS

- verdict_id: U4-UNIT-SR5
- subject: UNIT · unit: U4
- reviewer: build-review worker 3ba88ce3 (independent non-maker; built, captured and fixed none of U4-FIX-0450; maker 836c00fe, r3 reviewer a1661003)
- reviewed_at: 2026-12-20 08:27 EST
- staging landed: muse/sz-next 1403d4146c49b20b4e581c46b267e367430bd9f9; publish fragments sha256 verified against scratch/u4-fix/publish/manifest.json (b036-040 dac78cfc4b89, b040-045 66ce3bdc0570, b046-050 b2e9c0f30869)
- basis: U4-FIX-0450-r3 PASS 84/100 (non-maker, frames judged there) re-checked by me on the frames and landed JSON named below; gate logs scratch/u4-fix/gate-landed/ (G1-G5+G8 PASS, G7 beat errors 0, G6 hand captures)
- supersedes: U4-UNIT-SR4 FAIL (2026-12-20 05:30 EST)
- capture frames checked (sha256 recomputed; opened and looked at):
  - `evidence/U4/landed-b037-blink-271-272.jpg` sha256 `9d194924b906ee19a027f45ca41eb341c092776e5bd2c8a6b89be3fe77bce391` (landed-tree captures 271.0-272.0 s at 10 fps)
  - `evidence/U4/landed-u4u5-seam.jpg` sha256 `0142c8c83d9687d1ce176594cfe81fbb82aa203a2780d3fae722695081b7c9cf` (landed-tree captures 326.3-327.4 s at 10 fps)
  - per-beat frames in U4-B041-R13, U4-B044-R16, U4-B045-R16, U4-B048-R16 (same date)

## Findings against U4-UNIT-SR4
- fixed_findings:
  - Hadi 04:10 second half under 50 ("stick to what we have decided"): U4-FIX-0450 removed the added animation; r3 PASS 84/100 non-maker, no major, every motion carries a PDF keyframe or transcript word. Per-beat records U4-B041-R13, U4-B044-R16, U4-B045-R16, U4-B048-R16 cite and close their FAILs.
  - Hadi 04:12 B037 grid discontinuity and crisp edges: fixed. Grid appears once and stays, soft fading edges, gentle centre pulse on "reference speed", lift into third dimension slowed to about 2 s. Landed blink sheet 271.0-272.0 shows the grid continuous through the lift, no blink/disappear, readout [6, 2, 0] (the [6, 2, 2] readout not in the PDF is gone).
  - Hadi 04:12:52 grid-to-screen camera jump: fixed, see U4-B048-R16.
  - Hadi 04:04 red X thick dark-green pair: absent in every frame 292.0-327.4; gates G8 PASS on B037, B041-B044, B046-B048 (warn-only u3-runabout chips), G1-G5 PASS, G7 beat errors 0.
  - Minors standing, none blocking (r3): bracket text crossfade 0.1-0.2 s at slot changes; Size/History labels detached from arrow tips; B043 tip swells small; keepsake card covers "carrack" about 0.3 s.
- standing item, not claimed fixed here: the boat rays / floor arrows are still space3d arrow prims / thin path strokes, not the Blender arrow family (R-ARROWS-BLENDER). That conversion is owned by the u3u4-boat-rays owner (AUDIT.md F13 handed off; main deferred the U4 space3d conversion pending scope/cost after this landing). G8 passes on the landed tree. This PASS covers the U4-FIX-0450 picture findings cited below, the same scope r3 judged; it does not close the Blender-ray conversion.
- Publish note: this PASS is the verdict record only. Live republish still waits Hadi's score/approval on the seam frames.
