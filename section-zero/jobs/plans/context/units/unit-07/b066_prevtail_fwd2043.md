# B066 prev-tail root check — fwd2043-1213 (2026-12-13 20:43 EST, r-399 dl20:50)

Row 19273 AUDIO-U07-PAUSE, claimed_by noema-forward. Live branch muse/section-zero-polish
head eafe0ef78df1605c64b1c969e473db1dacc69baa (unchanged since fwd2013/fwd2033).
unit-07.json blob c8686cec86f34bb0feb40a2f89edef72c7393892 25835B identical;
unit-06.json blob 117823fc2661ac378be733aec2884bf293c63cdd 18585B fetched this wake
(one bundle GH2 with validate_compartments/audio_layout/music_fill/scene_include +
capture/scenes/tools/system trees, Topic135).

## Prev-tail check CLOSED (owed since fwd2033)
True silence = prev tail_s + (prev dur_s - speech_end) + lead_s + speech_start.
- B065 (unit-06 last beat): lead 0.25 tail 0.239188, ravi-b065 dur 6.901125 speech [0.0, 6.9]
- B066: lead 0.25 tail 0.2, ravi-b066 dur 6.840667 speech [0.0, 6.84]
- B067: lead 0.25, ravi-b067 dur 6.104208 speech [0.0, 6.1]
- ENTRY B065->B066 true silence = 0.239188 + 0.001125 + 0.25 + 0.0 = 0.490313s
  UNDER FEEL floor 0.6 / target 0.8-1.0 (r-399). Worse than fwd2013 assumed 0.45/0.55 recipe.
- EXIT B066->B067 true silence = 0.2 + 0.000667 + 0.25 + 0.0 = 0.450667s, under floor.
- Exact 2-value fix for 0.80s both sides: B066 lead_s 0.25 -> 0.559687,
  tail_s 0.2 -> 0.549333. No other beat touched; no absolute film second stored.
- All 12 unit-07 joins true silence 0.4507-0.4922s, every one under 0.6 floor
  (array order B066,B067,B068,B068.1,B071,B076,B073,B075.1,B072,B078,B081,B082,B079).

## Validator bundle paths now exact (tree-verified GH2, no guessing)
section-zero/muse-polish/tools/validate_compartments.py (22010B, check(root_path),
imports scene_include from ../system/capture), tools/audio_layout.py (2850B, ROOT --check /
--lead/--tail, then sequence_cache.write), tools/music_fill.py (10716B, ROOT --write/--check),
system/capture/scene_include.py (3801B, imports scene_sequence when spec.sequence),
system/capture/scene_sequence.py EXISTS (tree-listed, content not fetched this wake),
tools/sequence_cache.py EXISTS (tree-listed). Root scene file still not fetched:
system/scenes/ contains section-zero/ fragments; root name/content owed next wake
in the same one-bundle fetch as scene_sequence+sequence_cache (GH cap: this wake
GH1 fetch + GH2 bundle + GH3 commit + GH4 postgrep, GH5 stale reserve; fetching
root+sequence now would breach or drop postgrep — split, never breach, learn2037).

## NOT claimed (L-663)
Ear check, validator run, music_fill run, live JSON edit, live push: NOT done.
Simulation + value measurement only. Row 19273 stays claimed, not done-unreviewed.
21888 render after live slice (r-399 serial). Planted checks: entry/exit recomputed
from raw dur/speech (not lead+tail shortcut — shortcut gives 0.489188/0.45, both
understate true silence); fix values re-substituted give 0.800000/0.800000.
