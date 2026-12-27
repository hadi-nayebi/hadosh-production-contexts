# REV-U4-GEN-INPUTS-2 — verdict: RIGHT WAY (0 must-fix)

Reviewed U4-GEN-INPUTS-2: work/u4-gen-inputs-2/ (README, retime_plan.py, cut_jump.py, movers.py, measure_pause.py + logs), unit4-build/GEN-INPUTS-DECISIONS.md + gen-inputs-decisions.json rows PA-1, PA-3, MU, U4-47, Z-AXIS, unit4-build/assets/groups.json notes[0]. Read-only. Dec 26 2026, 14:15–14:25 EST. Commands from PROJ.

## Round-1 must-fixes
1. **PA-1 route — closed.** No render.json scene_props; build + compare at 1962 vs v3 unchanged; kit/retime_scene.py `--pauses '[[119,-9],[1290,-3]]' --expect 1950` on a copy; voice cut samples 190,400–204,800 (re-run: -240 dBFS, margins 0.95 s / 0.56 s to B036 offset / B037 onset f145); sound.json pauses same list; bed one continuous run from 8574735, 3,120,000 samples = 65.0 s = 1950 f; Unit 5 in-point −19,200 samples. Chunks C1 1–671, C2 672–1286, C3 1287–1950 (re-ran retime_plan.py: identical). Unit spec frame_start 1 / full scene (retime_scene asserts frame_start 1), so the copy is retimable.
2. **Edit list new-basis only — closed.** PA-1/PA-3/U4-47 all say [[119,-9],[1290,-3]] only; U4-47 no edit (1673 → 1661). No `scene_props`, no `1685` as an edit, no `~1274` in the MD. Census (round-1 census.py) count_outside 0 (census.log). Unseen plant: U4-47 apply rewritten as "f1514 plus seventeen (1514,+17)" → flagged OLD-BASIS-OR-AMBIGUOUS, count_outside 1 (plant.log). Builder's own known-bad [1685,28] → n_new 1978 (double apply caught).

## Z-AXIS — right
Single Z = story asset 'B036 | Speed axis' from f58 at the hub, kit grid z_axis false (no duplicate spindle), no on-screen "Z"/"axis" word, SPEED label on the spoken word in B037. Story order holds (B036 introduces the upward direction). groups.json notes[0] matches.

## P=119 — acceptable, viewer would not see it
Re-ran cut_jump.py 119: camera constant, 0 presence/colour flips, largest non-grid jump between kept f119→f129 = 1.06 px at 1280×720 (≈0.4 px at the 512 draft, ≈1.6 px at 1080p) on a label that is already drifting slowly, plus a 1% arrowhead scale step; grid 0.3 px. Voice is silent across the cut and the B037 onset (f145) lands after it, so nothing word-synced is skipped; the speed grid enters ≥ f143 in GEN (SO-1), after the dropped frames. A sub-2-px step on drifting content during a pause is below what a viewer sees. Honest limit is named and the GEN dump re-proves.

## PA-3 — right
1.70 s at −38/−35 dBFS (the 1.59 s reading ends on an isolated click ~20 dB under speech); trim −3 f → 1.60 s = the ~1.6 s rhetorical-question value, within bounds. v3 cut window f1291–1294 0 movers, cut_jump P=1290 0.00 px; condition that NE-1 axis shrink (~f1300) stays out of the window is in the row.

## ARCHIVE (not blocking)
- PA-1 fallback has no terminal rule: "GEN dump re-proves strict stillness, else re-pick inside f97–133" — v3 has no strictly still span, so if GEN copies v3 motion no P passes "strict". Builder of the retime step should accept the minimum-jump P with camera constant, 0 flips and non-grid jump ≤ ~1.1 px @1280 (today's P=119 standard) rather than stall. Disposition: lesson for the retime/spec-fill builder (section_zero_unit_upgrade).
- B036→B037 after trim = 1.51 s at −40 dBFS (1.50 nominal): within rounding of the 1.5 s bound.
