# REV-KIT-SETS-OPTIONAL-2 — verdict: right way

Reviewed KIT-SETS-OPTIONAL-2 (code-done ~15:11 EST Dec 26 2026), the redo of
REV-KIT-SETS-OPTIONAL's must-fix. No must-fix. Unit 5's declared-absent shape
now passes every consumer of `sets.library`.

## Critical list coverage (rerun myself, under cpulock)
- Consumer census: `grep sets.library|library_reason kit/*.py` → build_unit
  (set_library, reviewed round 1), preflight `_probe_L1`, check_expect
  `builder_resolution`, dryrun seed, selftest_checks mutations. No other
  consumer. Live census: U1–U4 `library` object, U5 null (`probe-rev.log`).
- Builder probes rerun: `probe.py` 19/19 PASS (`probe-rerun.log`) — live
  `unit5-build/spec/sets.json` passes `_probe_L1` and builder_resolution
  sets_collection; null no/blank reason, null+movers, library=true, missing
  key, declared missing file each refused by name in BOTH consumers.
  `probe_seed.py` 4/4 PASS (`probe-seed-rerun.log`).
- Reviewer probes (`probe_rev.py`, `probe-rev.log`, 24/24 PASS): shapes the
  builder probe lacks — library `[]`/`{}`/`"x"`/`0`/`123`, reason `123`/`[]`
  (unseen plant), groups missing/`[]`, null+movers-as-list — each refused by
  name in both consumers, no crash. Null+reason+rigged declared accepted with
  no sets problem (dictionary still built). A `static_set` layout object
  under no-set is named unresolved against the empty sets census, not passed.
- Frozen Units 1–4 identical: reran `equiv.py` + `compare.py` vs
  `work/kit-multi-hub/baseline/frozen-before` → IDENTICAL, all 5 specs
  (`equiv.log`, `compare.log`), same shas as builder.

## 7 pre-existing preflight selftest FAILs — confirmed, owners named
None traces to this redo: `build_unit.py` (14:28 EST) and `arrow_layer.py`
(14:44 EST) predate the redo's files (14:52–14:54 EST) and were untouched.
- 6 FAILs (layer enumeration, 3 run_layer controls, U1/U2 live): unclassified
  `set_library`/`dictionary_declared` helpers from KIT-SETS-OPTIONAL round 1.
- 1 FAIL (enum consumption): arrow_layer dispatch fields from parallel
  KIT-MULTI-HUB; owner REV-KIT-MULTI-HUB (running).
New sets.library cases in that selftest all PASS. Archive rows appended.

## MUST-FIX
None.

## ARCHIVE
- Unclassified build_unit helpers (above): disposition lesson, worker_build
  rule 2 (consumer coverage — classification gate is a consumer).
- Arrow enum FAIL: disposition lesson, worker_build rule 2 (REV-KIT-MULTI-HUB
  closed right way 15:16 EST without handling it).
Archive check still exits 1 on pre-existing lines 427/436 only (my rows valid).
