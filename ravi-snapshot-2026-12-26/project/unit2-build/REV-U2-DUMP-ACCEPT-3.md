# REV-U2-DUMP-ACCEPT-3 — verdict: SHORTCUT (narrow)
Reviewer 4727a8e0, 2026-12-25 05:28–05:30 EST. No Blender/ffmpeg/full CI; every test alone under cpu.lock nice 15.

## Holds (rerun)
- `--selftest` 37/37; real dump `--exclude-clear-copies 297` PASS rc 0, 18 intervals / 326 frames, 4 unproven listed.
- Round-2 probe `scratch/rev-dump-accept-2/probe.py`: 0/8 misses (driver, NLA, v_first, v_last, vmin<0, modifier all FAIL).
- Redo items 1–2 done; U2-VERIFY-COMP-LINKS closes the 4 named unproven items (counts, links, RLayers.layer, Fac every frame, exclude flags). U2-COMPARE depends on U2-INV-FADES-18 (set 05:25).
- dump_build.py writes `drivers`/`nla` keys only when present, so absence = none: the compositor-tree check is sound.

## Defect: animation sources outside the compositor tree, and NaN, pass (probe `scratch/rev-dump-accept-3/probe3.py`, 7/17 miss)
The proof "outside the intervals the picture is ViewLayer only" rests on: both layers enabled, compositor on, Fac = curve.
The dump also records `scene.anim` (live: null), and the waiver never reads it:
- scene F-curve on `view_layers["ViewLayer"].use` / `view_layers["Under the prints"].use` -> PASS (layer `use` was read at one frame);
- scene F-curve on `use_nodes` -> PASS;
- scene driver on `node_tree.nodes["Mix"].inputs[0].default_value` -> PASS (overrides Fac from outside the tree's own anim data);
- scene NLA -> PASS.
And fail-open comparisons: `vmin = NaN`, `v_last = NaN` -> PASS (`abs(nan) > 1e-6` and `nan < -1e-6` are both False).
Live PASS stays true (scene.anim null, values finite); the claim is wider than the proof.

## Basis
Blender Manual: Drivers override keyed values and any RNA path reachable from the owning ID can be driven
(https://docs.blender.org/manual/en/latest/animation/drivers/introduction.html); a view layer's Use for Rendering decides
whether it renders (https://docs.blender.org/manual/en/latest/scene_layout/view_layers/introduction.html). Fail-closed
validation: compare with `not (x >= 0)` / `math.isfinite`, never a test NaN slips through. worker_ops: claim scope = proven scope.

## Right way (redo U2-DUMP-ACCEPT-4, ~5 min, no Blender)
1. Waiver FAILs when `scene.anim` has any F-curve, driver or NLA whose path touches `view_layers`, `use_nodes`, `node_tree`
   or `render` (or simply: scene.anim must be null/empty for the waiver — live is null). Known-bads = the 5 probe shapes.
2. Fac values fail closed: `isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)` for v_first, v_last,
   vmin, vmax. Known-bads NaN/inf.
3. U2-VERIFY-COMP-LINKS reads Fac per frame *after scene.frame_set* (evaluated, so any driver anywhere is included) and
   records each view layer's `use` and `scene.use_nodes` per frame (must stay True).
