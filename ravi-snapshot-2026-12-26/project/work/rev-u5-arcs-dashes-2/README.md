# REV-U5-ARCS-DASHES-2 — verdict: right way (no must-fix)

Build under review: U5-ARCS-DASHES-2 (consumer declarations redo of
REV-U5-ARCS-DASHES MF1). Reviewer evidence in this folder: `probe.py`/`probe.log`
(125 PASS), `common-width-rerun.log`, `test-screen-floors-rerun.log`.
No Blender session (slot on Unit 4); no spec/kit/deliverable edits by reviewer.

## Critical list coverage (real product, live files)

- Census from live `unit5-build/spec/arrows.json`: 13 boats, arcs/dashes/
  glow_runs ids identical; 6 landed axis ids. Reviewer probe read boats/spans
  from the live spec, not the builder's lists.
- Screen-floors classify AND scope, all 13 boats: `Arc | *` and `Dash | *`
  excluded with reasons, `Glow run | *` line, `Common run` line,
  `Mean • shaft` (+ edge) line, `Mean • head` head, landed `Axis dash | *`
  excluded. Scope over built names: 16 judged, 32 excluded, no refusal —
  the MF1 "unclassified candidate objects" gate failure is gone.
- Exclusion reasons verified in kit source: dash radius driver holds
  `max(width_px, 1.5 px floor)` (kit/arrow_layer.py build_dashes, live
  width_px 2 for all 13); arc radius derives from the tip arrow's shaft_d
  single source (plan_bend), judged as `Shaft | <boat>`; both base meshes
  empty, so exclusion (not LINE) is the measurable form, same as landed
  Axis dash precedent.
- Widths judged: Common/Glow/Mean are LINE/HEAD in scope, so the gate
  measures them. Common-run radius lift verified live: spec radius
  0.0007631; reviewer rerun of common_width.py: min width 1.6 px, 0 of 342
  frames below 1.5 px (v7 centreline/camera proxy, rig-refit deviation
  named by builder). test_screen_floors.py rerun: ALL PASS.
- Compare declarations: 76 entries, kinds only `gen_only` (32 objects) and
  `removed_v6/must_not_draw_gen` (44 entries, 30 objects) — both kinds named
  in the real consumer `unit6-build/compare_u6.py`; no inert `intended`
  entries. Every gen_only span equals the live spec drawn_runs (Arc/Dash/
  landed, all boats); removed `Arc | <boat> 32` declared once per boat with
  span = arc span; all spans within 1–3380.
- Alpha-true: reviewer interpolated alpha over every gen_only span from live
  spec keys — minimum 0.0015 > 0, so compare_u6's gen-only-alpha rule cannot
  false-fail its own spans. Extractor binds both the 0.0015 lift and the
  0.0007631 radius, so a rerun cannot revert them.
- Absent/undrawn/alpha-0 plants: builder probe plants fail by name for
  Arc/Dash/landed (probe.log in work/u5-arcs-dashes-2, 75 PASS); reviewer
  verified the judge forms exist in compare_u6 source (gen-only-absent /
  not-rendered / undrawn / alpha, must-not-draw-gen), so the plants exercise
  real consumer rules, not invented ones.
- Unseen spelling plants (reviewer, not in builder probe): `Glow run | Canoe`,
  `Glow run | canoe.001`, `Arc | canoe 32` (v7 segment name), `Dash | canoe-2`,
  `Mean • head edge`, `Glow run | houseboat2`, `Dash | speed boat` all
  classify None and scope refuses each by name. `Common_run` / `Arc|canoe`
  classify None and miss SCAN as MESH, but scope candidates them as CURVE
  and refuses by name (probe.log); kit builds exact names only (census
  above), so no live input reaches the MESH miss — archive, dropped.

## MUST-FIX

None. MF1 redo scope fully covered: six names classified/scoped, widths
judged, common radius lifted above floor, gen_only + removed declarations in
compare vocabulary with alpha-true spans, plants refused by name.

## ARCHIVE

1. `Common_run`/`Arc|canoe` MESH names miss SCAN (CURVE still refused).
   Disposition: dropped — kit builds exact names, live census exact, no
   consumer reads the misspellings.
2. Glow/Arc far-frame widths under 1.5 px for thinnest boats: builder named
   limit, judged as lines by the gate (not hidden); unit-wide shaft floor
   sizing is separate work. Accepted on that evidence, not re-archived.

## Named limits

- No Blender session: evaluated geometry rests on the original job's
  Blender proof (REV-U5-ARCS-DASHES) and the v7 proxy width measurement;
  declarations themselves are spec/code data, measured live above.
- Mean head GEN tail 3356–3380 and same-name matrix/colour judging remain
  Unit 5 compare design (builder named limits, outside MF1 scope).
- Dry run C4 not rerun by reviewer (would rewrite chunk spec copies;
  builder dryrun-c4.log PASS stands).
