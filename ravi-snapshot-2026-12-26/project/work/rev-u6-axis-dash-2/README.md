# REV-U6-AXIS-DASH-2 — verdict: shortcut (1 must-fix)

Reviewed U6-AXIS-DASH-2 vs REV-U6-AXIS-DASH must-fixes. Original
U6-AXIS-DASH shortcut verdict is superseded by this redo chain; the redo
itself is shortcut for the one item below. No Blender.

## Right (rerun under cpulock --job REV-U6-AXIS-DASH-2)
- 60 per-piece `removed_v6/must_not_draw_gen` entries, full-film span
  [1,2323] (correct: ref pres=1 all frames, alpha 0 outside visible run,
  compare drawn=pres+scale), + 3 `gen_only` Axis dash entries at per-axis
  spans 340-699/349-699/359-699; fill mirror identical; prose MF13 row gone.
  Census (probe.log): 82 entries, kinds removed 69 / intended 9 /
  must_not_draw_gen 1 / gen_only 3; axis 60+3.
- Builder probe PASS (probe-rerun.log): live PASS removed_declared 60,
  gen_only_declared 3; removing either entry kind FAILs by name only;
  dash drawn before span FAILs by name. My plants: ref draws gen_only name
  FAILs presence-mismatch; GEN draws removed piece FAILs must-not-draw-gen;
  conflicting removed+gen_only FAILs.
- Screen floors: `^Axis dash \| ` in LINE_PATTERNS (not EXCLUDED), classify
  line x3, scope admits, table row line, 1.553px passes / 1.244px FAILs
  1.5px floor by name. test_screen_floors ALL PASS.
- compare_u6 --selftest PASS; dryrun unit6-build/spec 1-702 PASS.
- TODO-FILL row now says drop the 60 layout pieces, owner U6-GEN-C1.

## MUST-FIX (redo scope = this one)
(c)+(a) gen_only is permission-only: absent or undrawn declared line PASSes.
My probe (probe.log): GEN without `Axis dash | axis-2` -> PASS
(gen_only_declared drops to 2, no failure); present but undrawn in span ->
PASS. The next consumer step is exactly the GEN-C1 merge (drop 60 pieces,
build 3 dashes); if that merge is missed/partial, compare PASSes a GEN
with axes missing and screen-floors never sees the absent object — Hadi
would watch a draft missing its axes behind a PASS. Fix in compare_u6:
a gen_only entry whose span intersects the judged range requires the
object present in GEN and drawn on every judged frame inside its span,
FAIL by name otherwise (absent and undrawn plants in probe/selftest).
Birthplace: exemption written as "may draw" without the presence half;
lesson folded into section_zero_unit_upgrade replacement-declarations line.
Rescope for round 3: cause removed is exemption-as-permission in compare
presence judging, not another entry-list edit.

## ARCHIVE (review-archive.jsonl)
- Kind substring match accepts `not_gen_only`/`gen_only ` (probe PASS);
  census 0 such kinds in 82 live entries, authored spec only: dropped,
  exact-kind tightening rides the must-fix edit if trivial.
- code_done derived entry cwd OPS for a PROJ-relative probe command:
  lesson, worker_build rule 1 (command reruns PASS from PROJ).
- classify unseen `Axis dash|axis-0`/`axis dash | axis-0` = None ->
  screen-floors refuses unclassified by name: correct fail-closed, no row.

Commands (cwd PROJ, heavy under `render-slot/cpulock --job REV-U6-AXIS-DASH-2 -- nice -n 15`):
- `python3 work/u6-axis-dash-2/probe.py` (probe-rerun.log)
- `python3 work/rev-u6-axis-dash-2/probe.py` (probe.log)
- `python3 unit6-build/compare_u6.py --selftest` (compare-selftest.log)
- `python3 unit3-build/test_screen_floors.py` (test_screen_floors.log)
- `python3 kit/dryrun_build.py unit6-build/spec --range 1-702` (dryrun.log)
