# REV-U4-KIT-GRID-AXES — verdict: shortcut (1 must-fix)

Reviewed 2026-12-26 ~16:00–16:20 EST. Real kit + spec, pure only (no Blender). Reruns under
`render-slot/cpulock --job REV-U4-KIT-GRID-AXES -- nice -n 15` (cwd PROJ), logs here:
- rerun-selftest_grid_asset.log: SELFTEST PURE PASS
- rerun-test_arrow_layer.log: ARROW LAYER TESTS PASS 176/176
- rerun-test_axes_option.log: AXES OPTION TESTS PASS 30/30
- rerun-proof_ne1.log: PROOF NE-1 PASS (current spec 15 fails, spec+fill 0, 11/11 probes CAUGHT)

## Critical list (covered)
- Absent option unchanged: diff of grid_asset.py vs backup = additive only (axes=None path sets bp unchanged; place() refactor
  `_grid_object` same calls); test_axes_option: Units 3–6 grid keys identical + drawn alpha max diff 0. PASS.
- One master grid: axes object = second `_grid_object` from the same `linked` (mesh collection, GN width group, material),
  same hub parent, same constant scale; only grid_base_line/principal + alpha/reveal keys differ. PASS (Hadi Dec 24 23:06).
- Same world transform / no jump at f94: same parent+scale by construction; drawn picture identical to old kit before the
  grid exit (max diff <1e-12); divisions identical every frame. PASS.
- Exit: real kit retracts 442→0 points over 1299→1313 (plant.log `none`), alpha held, gone from 1313. PASS.
- Exit placement: after B044 last word f1270, clear of PA-3 1290..1294, before register f1324, C3 start. PASS.
- Pulses: B038 'size' f486 → peak f490, 'history' f499 → peak f503 (word frames from rows_a_lib re-anchored to take
  onsets, residual ≤2 f), 1→1.12→1 over 14+14 = Unit 3 Tag | SIZE 289/303/317 vocabulary. PASS.
- z_axis false kept (only Z = B036 | Speed axis). PASS. Story order: tags/lines only continue from f1 (Unit 3 carry). PASS.

## MUST-FIX 1 (a + b + c): history-axis rods B023 EARLIER/RECENT have no Unit 4 lifetime
census.log (COUNT_OUTSIDE 29; 19 are notches/Origin/Ink|smaller that correctly leave f≤93 or are always_visible empties):
10 objects of the arrows.json `history_axis` rods — Rod/Arrowhead/History vector/length/head | B023 EARLIER/RECENT —
have NO hide-render runs, NO always_hidden entry and NO anim keys in unit4-build/spec. kit arrow_layer keys visibility
only for tip arrows; spec_eval.hide_plan keys only listed objects ⇒ the rods are built at rest scale 1 and drawn f1–1962.
- Unit 3 hides them after f555/f641 (u3-hide-render + History vector scale → 1e-5), so they POP IN at the 3→4 join
  (Hadi no-jump/story order), sit on the history line through the shrink, and stay after the grid axes and tags leave at
  1313 — a second history axis beside the B045 register's History | Arrow (f1393).
- NE-1 decision says "arrows + titles" leave by shrink; DECISIONS-APPLIED NE-1 assigns history_axis lifetime to the NE-1
  owner (ROWS-B handed NE-1 to this job); intended-difference axes-kept-past-f93 proof text claims "history_axis arrows +
  titles drawn f94-1312, gone by f1326" — false for the built rods.
- Birthplace: apply_c1_decisions_u4.py wrote the NE-1 intended difference + 'pending' disposition naming history_axis
  lifetime; the NE-1 fill/proof enumerated TAGS + AXIS_EMPTIES only (ne1_lib.TAGS) and never censused arrows.json.
- Fix (atomic): give the 10 rod objects their Unit 4 runs in the NE-1 fill. Recommended: hidden all of Unit 4
  (always_hidden, or remove history_axis from unit4 arrows.json) because Unit 3 ends without them and Unit 4's history axis
  is the grid principal Y line + EARLIER/RECENT tags (v3 'Major axis'); correct the intended-difference text. Add a proof row
  "every arrows.json history_axis object has a lifetime" + probe.
- ALSO AFFECTS C1 NOW (outside this job, flag to coordinator): the C1 spec has the same arrows.json history_axis with no
  runs ⇒ C1 draft likely shows the B023 rods from f1. Verify on the C1 GEN dump (presence of `Rod | B023 EARLIER` at f1).

## ARCHIVE
- A4 / test_axes_option "retraction monotone" accept a pop exit: plant `pop` (lines held full 1299–1312, cut at 1313) and
  `half` both PASS proof_ne1 (plant.log). Live kit is correct; check is not consumed by a gate. Lesson: a shrink check
  requires drawn count strictly falling over the exit and ≤ a small fraction one frame before leave.
- Prose: intended-difference says register f1327 / "gone by f1326"; fill uses register 1324, gone 1313. Text only.
- arrow_layer backup diff also carries U5-ARROW-3D tip-arrow code (another job, landed between backup and now); the
  "absent option = pre-change kit" proof for arrow_layer relies on test_arrow_layer 176/176, not a byte diff.
