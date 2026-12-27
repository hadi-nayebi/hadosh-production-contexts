# REV-SYS-REDO-CHAIN-CLAIM-ENUM — verdict: right way

No must-fix. Report-tier, read-only; heavy runs under
render-slot/cpulock --job REV-SYS-REDO-CHAIN-CLAIM-ENUM; no Blender,
pins/manifests/delivery untouched.

## Critical list covered

- Derived re-run identical in substance: from OPS
  `python3 test_redo_chain.py` rc 0, 154 PASS / 0 FAIL, ALL PASS
  (rerun.log beside this file; diff vs builder probe-rerun.log is
  only cpulock wait and live counts 1284→1287 jobs, 426→428 REV-).
  Claim enumeration line: 324 cells, registration cap == launch
  cap == drift capped, build+review refused by type vocabulary only.
- Diff vs builder `pre/` confined to ops `test_redo_chain.py`:
  docstring, fixture duty in `_entry_ready` (est_min default;
  scheduled fixture review naming a build/research job entering
  code-done, same edit), `attempt2` cap-specific helper (cap
  refusal = "redo chain cap" in message AND file unchanged),
  enumeration assertion, held fixture reason lengthened.
  Production modules predate the builder (redo_chain.py Dec 25,
  jobsdb.py 06:12 EST, drift_check.py 06:29 EST; builder started
  06:38 EST) — no production code changed, as claimed.
- Decision sound: build+review must not register/launch (one type
  per job, worker_ops; jobsdb.TYPES closed vocabulary, only
  research+build grandfathered; verdict copying copies nothing
  for build+review) and drift must not cap it (REV- exempt or
  copied verdicts double-count). Cap predicate agreed everywhere;
  the old enumeration conflated cap refusal with any refusal.
  Independent census: 1287 jobs, build+review live [], TYPES as
  claimed. Known-bad first stands: before.log 125 PASS / 29 FAIL
  lines (+ final FAIL), gates landed after registration broke
  fixtures; fixture duty satisfies them, weakens none.
- Own hostile probes ALL PASS (plants.py/plants.log, scratch
  registers only): build+review REV- registration and launch
  refused by vocabulary by name, not cap, file unchanged, drift
  predicate does not cap; build+review in capped bare chain and
  REV- naming own base refused by cap by name; under-cap build
  positive control registers.
- Mutant proof the enumeration bites: scratch copy of ops modules
  (real copies, inodes asserted different, removed after) with
  REV- + other-target exemption broken in redo_chain.py: test
  rc 1, 17 FAIL lines including the 324-cell claim enumeration
  (mutant.log).
- Test already classified report-tier in kit/ci.py
  (`redo-chain`: REPORT); no new test file, no CI owed.
  `jobsdb.py check` rc 0, OK 1287 jobs, only pre-existing residue.

## Archive

None. Builder's named limits are in worker_build rule 12 form and
accepted on that evidence, not re-archived: enumeration proves cap
agreement, not every other gate cell-by-cell (only cap consumers
are jobsdb.update and drift_check.r_redo_chain, both enumerated;
build+review vocabulary refusal asserted, other gates
fixture-satisfied); no known-bad catalogue (no predicate built or
changed; enumeration + hostile sections are the proof, mutant
above confirms).
