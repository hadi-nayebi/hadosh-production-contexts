# KIT-SETS-OPTIONAL-2 — code-done Dec 26 2026 ~15:11 EST

Redo of KIT-SETS-OPTIONAL per REV-KIT-SETS-OPTIONAL must-fix: the two other
consumers of `sets.library` now judge the declared-absent shape
(`library: null` + `library_reason`, no rigid movers) exactly as
`build_unit.set_library` does, with the same named refusals.

Changed (build_unit.py / arrow_layer.py untouched):
- `kit/preflight_build.py` `_probe_L1`: missing key refused as before; null
  without/blank reason refused by name; null + rigid_movers refused by name;
  non-object non-null (`library=true`) refused by name; declared object path
  unchanged. Guard cases + positive accepted case in its selftest.
- `kit/check_expect.py` `builder_resolution`: same refusals under
  `sets_collection`; declared-absent resolves no collection and owes no sets
  census; stale "dereferences always" comment replaced.
- `kit/selftest_checks.py` guard mutations: null-no-reason, library=true,
  null+movers (where movers declared), plus positive accepted shape with no
  sets census.
- `kit/dryrun_build.py` seed: truthy non-dict library, non-dict
  groups/rigged_assets/rigid_movers refuse by name (ValueError), not
  AttributeError; selftest cases added.

Proof (logs beside this file, heavy steps under cpulock):
- `probe.py` all PASS: live `unit5-build/spec/sets.json` shape passes
  `_probe_L1` ([]) and builder_resolution sets_collection part; each refusal
  named in both consumers; declared missing file named; U1–U4 declared sets
  no library problem.
- `probe_seed.py` all PASS named seed refusals.
- Frozen Units 1–4 equiv vs `work/kit-multi-hub/baseline/frozen-before`:
  compare IDENTICAL (all 5 specs, `compare.log`).
- Preflight selftest: all new cases PASS; 7 pre-existing FAILs unrelated to
  this change (unclassified `set_library`/`dictionary_declared` helpers from
  KIT-SETS-OPTIONAL, arrow_layer enum from parallel KIT-MULTI-HUB) —
  `preflight-selftest.log`. Not fixed here: outside this job's boundary.
