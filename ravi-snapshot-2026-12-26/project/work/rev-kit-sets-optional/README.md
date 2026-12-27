# REV-KIT-SETS-OPTIONAL — verdict: shortcut (1 must-fix)

Reviewed KIT-SETS-OPTIONAL (code-done 14:35 EST Dec 26 2026): `kit/build_unit.py`
`set_library`/`dictionary_declared`, L1_sets, L4_anim. Diff vs
`work/kit-sets-optional/build_unit.py.before` is exactly those helpers + the two
call sites; no other kit file touched by this job.

## Critical list coverage
- Units 1–4 unchanged: reran from PROJ under cpulock
  `python3 work/kit-multi-hub/equiv.py work/rev-kit-sets-optional/frozen-now2`
  + `compare.py work/kit-multi-hub/baseline/frozen-before …/frozen-now2`
  (`equiv2.log`, `compare2.log`). U1/U2/U4 byte-identical; U3-full/U3-c1 differ
  only by `arrows.…hub (get)` accessed-path lines from the parallel
  KIT-MULTI-HUB edit of `kit/arrow_layer.py` (mid-edit `_occurrence` NameError
  seen in the first rerun, `compare.log`, gone in the second). Layer statuses
  identical (`layer-compare.log`): L1 ok everywhere, L4 as baseline.
  U3-full/U4-full dry runs fail in baseline too (TODO fills), matched.
- Builder probes rerun: `python3 work/kit-sets-optional/probe.py` → 12/12 PASS
  (`builder-probe.log`).
- Reviewer probes (`probe.py` here, `probe.log`): documented Unit 5 shape
  (library null + reason, no rigged, no dictionary_rig.json) → dryrun L1 ok,
  L4 ok, no dictionary read. Declared set with missing file → L1 gap naming
  collection+path. `{path only}`/`{collection only}` → KeyError by name.
  Null library + rigged declared → L1 ok (dictionary still built).
  Census: live `unit{1..4}-build/spec/sets.json` all declare
  `kit/workshop_set.blend` + rigged `dictionary` (0 outside claimed shapes).

## MUST-FIX (c: feeds a later step — the Unit 5 build cannot pass admission)
The documented Unit 5 shape is rejected by the other consumers of
`sets.library`, which this job did not teach:
- `kit/preflight_build.py` `_probe_L1`: `library: null` → 
  `['sets.library missing or not an object']` (reviewer probe, first line).
- `kit/check_expect.py` `builder_resolution` (~line 1026, comment still says
  "build_unit dereferences sets.library.collection always"): null library →
  `sets_collection: sets.library missing or not an object` + collection name
  problem, so the census gate fails a no-set unit.
Live consumer already producing the shape: `unit5-build/extract_spec_u5.py:331`
writes `library_reason=…` (U5-SPEC-EXTRACT running). So Unit 5's spec, built
exactly as this job's README directs, is refused by preflight/builder_resolution
before Blender — or the extractor invents a fake set to pass, which is the
workshop-in-computer-space defect this job exists to prevent.
Birthplace: brief boundary "build_unit.py only" + worker_build rule 2
(coverage from the consumer, twin consumers probed together) not applied to
`sets.library`. Lesson folded into worker_build rule 2 same hour.

Redo scope (exactly this): teach `preflight_build._probe_L1` and
`check_expect.builder_resolution` the declared-absent shape with the same
refusals as `set_library` (null without/blank reason refused by name; null +
rigid_movers refused by name; non-object non-null refused), update the stale
check_expect comment, add guard mutations (selftest_checks/preflight probes)
for null-library accepted + each refusal, and prove: frozen Units 1–4
equiv/preflight unchanged, Unit 5 shape passes _probe_L1 and the
sets_collection part of builder_resolution. Registered as
KIT-SETS-OPTIONAL-2 (redo_of KIT-SETS-OPTIONAL).

## ARCHIVE
- dryrun seed crashes (AttributeError, unnamed) on truthy non-dict
  `library=true` and non-dict `rigged_assets` string/list, instead of a named
  refusal. No a/b/c: preflight names both shapes before dryrun in admission;
  no live spec holds them (census above). Disposition: job
  KIT-SETS-OPTIONAL-2 (same consumer pass).
- `library {path:123, collection:456}` → TypeError unnamed at L1. No a/b/c:
  preflight `_path_problem` + collection string check name it first.
  Disposition: dropped.
