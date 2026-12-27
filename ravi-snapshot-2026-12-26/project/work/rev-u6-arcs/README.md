# REV-U6-ARCS — right way (Dec 26, 2026)

Reviewed U6-ARCS: kit `curve_arcs` route (plan/validate in plan_arrows+plan_layer,
preflight material census in build_unit, build_curve_arcs world-space CURVE tubes,
verify_layer, anim double-key refusal), spec 4 items arc-0..3, intended 48 removed
+ 4 gen_only. No Blender (per brief; GEN build proves objects in Blender).

Critical list covered:
- Real product/claim: reran under cpulock --job REV-U6-ARCS (rerun.log):
  probe PROBE PASS (4 planned, 48 baked covered, drawn GEN 1065-1350 per group
  1065/1128/1145/1207-1350, sphere spread ~1.4e-7, alpha refit err <=1.83e-4,
  intended 48+4, layout excluded == removed set), kit/test_arrow_layer.py PASS 213/213.
- Live-spec dryrun now PASS (dryrun-live.log, range 703-1319, cpulock): the builder's
  temp-copy note is superseded — sibling glow_runs (owner U6-LIGHT-SWEEP, now code-done)
  is consumed by the kit; no refusal remains. Builder's temp-copy dryruns were honest.
- World space/story order: identity-transform CURVE, POLY through declared world points,
  CONSTANT hide_render outside drawn_runs incl. after last run (_hide_keys); nothing
  drawn before GEN 1065 or after 1350; alpha fade exit as v5g, peak alpha 0.79 all groups.
- Consumer coverage: every item key consumed or refused by name (CURVE_ARC_ITEM_KEYS);
  material "Glass • object emission" same object-colour route as tip arrows, resolved in
  preflight census; anim double-key refused; duplicate/falsy/NaN/bool/coincident/
  zero-radius/reversed-run/alpha>1/missing-material known-bads in kit tests.
- Spelling/shape: census top keys + item keys of live arrows.json (plants.log);
  unseen plants curveArcs and Curve_Arcs refused by name at plan_arrows top-key check;
  drawnRuns item key and e-notation string radius refused by name.

MUST-FIX: none.
ARCHIVE (dropped, in review-archive.jsonl):
- verify_layer checks curve type/bevel/point count, not point values/material/hide keys;
  build writes directly from the validated plan and GEN dump compare judges the result,
  so no a/b/c today.
- color_keys wholly outside drawn_runs plan successfully; hide_render keeps it undrawn
  and no live item does this (keys bracket each run), so no a/b/c.

Verdict: right way. U6-ARCS and REV-U6-ARCS closed.
