# REV-KIT-SELFTEST-INFO-STANDIN — verdict: right way (no must-fix)

Reviewed KIT-SELFTEST-INFO-STANDIN against its task, claim_proof and evidence
(work/kit-selftest-info-standin/). Critical list (check/gate type + every job):
real product judged, claim matches built, known-bad first, fails closed by
name, nothing in front of Blender/delivery, heavy steps under cpulock.

## Covered

- Keep-all-13 decision sound: every layer + verify stubbed, fake bpy carries
  only factory reset + scene dict; cases judge plain-code sequencing in
  build_unit.main() (selftest FAIL/crash recorded blocks_build False, build
  proceeds). No Blender-evaluated check duplicates that; retirement would
  lose the only proof of "Blender never waits on code tests". All 13 cases
  classified keep with reasons in builder README table; case 8 added.
- Diff vs builder pre/ confined to kit/test_selftest_info.py: layer_names
  derivation, run_main stubbing derived layers (stub returns {} / 'cam'),
  proceeded(layers), case 8. No build_unit.py change, no pins/manifests/
  draft/delivery, no Blender.
- Derivation from source, not a hand list: L* functions main() calls in call
  order (AST), exact set equality vs L* definitions minus helpers, missing/
  extra/duplicated named; no main() refused by name. Live main() layer calls
  verified unconditional statements (reviewer AST walk: only If/Try bodies
  call log/len).
- Known-bad first stands: before.log FAIL 7/13 rc 1, layers stop at L6b_rigs,
  KeyError 'objects' / AttributeError objects at real L6d_camera_children.
- Derived re-runs identical: from PROJ `python3 kit/test_selftest_info.py`
  under cpulock (98 s total incl. queue) rc 0, PASS 14/14, PASS/FAIL/derived/
  real lines diff-identical to after.log (derived-rerun.log); builder probe
  re-run byte-identical to probe.log (PROBE PASS 5/5); from OPS
  `python3 skills-audit/run_skill_commands.py judge` rc 1, 8 PROBLEM lines,
  none naming test_selftest_info (judge-rerun.log).
- Own plants ALL PASS 8/8 (plants.py/log, temp copies, real build_unit.py
  copy): duplicate L7 call refused naming duplicated; alias call refused as
  missing L7_sound; non-L raising layer in main fails loud (proceeded False);
  missing build_unit.py FileNotFoundError naming path; kitdir None TypeError
  (fails closed).
- Named limits accepted on rule-12 evidence, not re-archived: skill line +
  commands-owners entry stale at close + film CI rerun (flagged for Ravi;
  editing now would make judge flag a failing stored run with no owner);
  case 4 real verdict FAIL 20/26 travels openly in side file, asserted, not
  re-judged; conditional layer call fails loud via proceeded.

## Archive (2 rows dropped, --check rc 0)

1. Derivation is keyed on the L<digit> sync-def convention: a non-L no-op
   layer, an async L9 layer, or a dead-branch call making L7_sound a
   "helper" each shrink the derived set silently (plants 4-6 measured).
   No a/b/c today: live census 14/14 layers L<digit> sync FunctionDefs,
   main() calls unconditional, a non-L layer that touches bpy fails loud
   (plant 3), sole consumer is this test. Dropped; revisit if a layer is
   ever authored outside the L<digit> convention.
2. layer_names(None) raises bare TypeError instead of refusing by name.
   Internal callers only (this test + probe), fails closed, no live input.
   Dropped.
