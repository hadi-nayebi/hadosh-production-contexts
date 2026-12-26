# Kit fix: overlap shrink stable in time (19:30–19:41 EST, Dec 23, 2026)

Cause (Unit 6 flicker, unit6-ravi-v2/CHANGES.md v3): `kit/arrows.py separate_baked_heads` ran per frame and "the smaller gives way" was a coin toss between equal heads.

Changed `kit/arrows.py` (sole editor):
- `separate_baked_heads` now = `overlap_need` (true triangles, 3.3 px pad, 11 px base floor; within 1.25x shrink together, clearly smaller gives way alone) + `stable_overlap_factors` (one constant factor per head per overlap episode, episodes <45 frames apart merged, eased ramps).
- Ramps: at least 20 frames, and longer for deep shrinks (`ramp_frames`), so no frame step is above 6% (`OVERLAP_RAMP_MAX_STEP`). Example: a shrink to 0.4 eases over 25 frames; to 0.2, over 48.
- `size_jumps(shrunk, unshrunk)` QA: flags frame-to-frame size steps above 8% that the unshrunk arrow doesn't have.
- The legacy `overlap_factors` is kept for old callers only. Signature unchanged, so arrow_hook (Unit 5 generator) works as before.
- Backups: `kitfix/arrows.py.pre-kitfix`, `kitfix/selftest_arrows.py.pre-kitfix`.

Tests (all pass, logs in `kitfix/logs/`):
- NEW `kit/selftest_overlap_stable.py` (plain python3). Reproduces the legacy swap (59 swaps in 60 frames). Unit 6 v2 FAILS: 510 jumps, 142 on houseboat/cutter. Unit 6 v3 PASSES: no flicker, no step above 8.5%. One smooth ramp step reaches 8.005% (galleon f895, a fixed 20-frame ramp), and the kit now lengthens that ramp. Kit rule rebuilt from the unshrunk heads: same 24 heads and same held factors as v3 (diff 4.8e-7), no step above 8%. It writes `kitfix/factors-v3-kit.json`.
- `selftest_arrows.py`: new Blender check that equal baked heads shrink together by one constant factor with the tip kept. The old smaller-head test offset was changed from 0.1 to 0.06, because at 0.1 only the circle footprints overlapped, not the true triangles. ALL PASS. `selftest_labels.py` and `selftest.py` ALL OK.

FOUND: Unit 5 v3 scene (`flicker/u5-heads-v3scene.json`) has the same flicker. The houseboat/cutter heads swap at 16 px, with 94 and 91 jumps, 92 and 89 of them reversals. Main ranges: f924–988, f1070–1142, f2973–2995, plus single frames 320, 489–495, 694, 768, 888, 1177, 1205, 1292. Coracle, kayak, canoe, galleon, longship and trireme have a few reversals each. Not fixed here (scene not mine). The fix is the same route as Unit 6: rerun the kit rule on the unshrunk heads, rewrite the location/scale key values, then range-render.

## Unit 5 v4 with the kit rule (19:29–19:42 EST, Dec 23, 2026)
Applied the kit (`overlap_need` + `stable_overlap_factors`, not a copy) to Unit 5's unshrunk heads (replay from
`Direction-05-Ravi-v2-pre-arrows.blend` proven exact vs v3: tips 0.01 px). Scene `unit5-ravi-v2/project/Direction-05-Ravi-v4.blend`.
- `size_jumps` proof: v3 271 jumps (185 houseboat/cutter) → v4 **0**. All named ranges 0: f320, 489–495, 694, 768, 888, 924–988,
  1070–1142, 1177, 1205, 1292, 2973–2995. Max per-frame step ≤6.0%. Key times identical. `unit5-ravi-v2/flicker/qa-kit.json`.
- Also fixed f1962 one-frame collapse (cause: straightening time-warp linearly blended the arc→shaft on/off switch). See unit5-ravi-v2/CHANGES.md v4.
- Not rendered: origin grid goes into the same scene; `unit5-ravi-v2/flicker/render_v4_full.sh` rehearsed.
