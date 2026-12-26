# REV-CI-CHECKS-COMPLETE — review of CI-CHECKS-COMPLETE (kit/ci.py completeness)

Reviewer: REV-CI-CHECKS-COMPLETE, Dec 25, 2026 03:13–03:19 EST. No Blender, no ffmpeg, no full
suite (Unit 1 render running); every test run alone under `render-slot/cpu.lock`, nice 15.
Builder probe: `work/ci-scratch/ci-checks-complete/probe.py` (rerun 15/15 PASS).
Reviewer probe: `work/ci-scratch/rev-ci-checks-complete/probe.py`.

## Verdict: shortcut

The three additions work for the cases they were tested on, and the gate stays fail-closed.
But this job existed to close completeness holes, and both new mechanisms still miss plausible
cases inside their own claimed scope: discovery is a top-level prefix scan of hand-listed
directories, and freshness hashes each check's argv[1] script but not the local modules that
script imports and executes. A completeness assert that only proves a convenient slice of its
claim is the same failure mode as the hand-maintained CHECKS list it replaced, moved one level up.
Redo registered: **CI-CHECKS-COMPLETE-2** (build/system, 10 min), re-review
**REV-CI-CHECKS-COMPLETE-2** after it. Right way written into `worker_ops` SKILL.md.

## Professional practice (independent research)

- Fowler, "Continuous Integration": the build must be self-testing, with a comprehensive suite
  run before integration; green must mean confidence no significant bug is present
  (https://www.martinfowler.com/articles/continuousIntegration.html). A test CI never collects,
  or a PASS that survives a change to code the check executes, breaks that meaning.
- pytest's standard discovery recurses into directories and collects both `test_*.py` and
  `*_test.py` (https://docs.pytest.org/en/9.0.x/explanation/goodpractices.html#test-discovery).
  This project also uses `selftest*.py` and `check_*.py` as test/check naming, so a discovery
  assert here must cover those conventions too, in every root, recursively (pruning
  backup/scratch), or state a narrower convention and enforce it.
- Bazel's caching model keys an artifact on a hash of its inputs; the input set must be the set
  that can change the output (https://bazel.build/versions/7.7.3/basics/distributed-builds).
  For a freshness gate the same principle applies at small scale: hash what the check executes
  (transitive local imports / declared inputs), not only the entry script.

## What is right (measured)

- 29 checks (18 kit, 11 ops). The three flagged ops tests are in CHECKS
  (strip-counter, headline-watchable, verdict-per-job), plus roles, roles-fix and
  verdict-rereview found during the job. Live discovery is clean (`discovery_problems() == []`).
- Builder probe rerun: 15/15 PASS — fake top-level `test_zz_fake.py` flagged, named exclusion
  clears it, edited outside-kit check script refused by new code and missed by old code
  (known-bad), unlisted test refuses the gate even with matching hashes.
- Freshness keys are path-qualified and include every argv[1] check script wherever it lives;
  `kit/ci.py` itself is hashed. Live `--require` still refuses the stale FAIL record (rc=1):
  fail-closed, correct while the render runs. Full suite correctly not run.

## Defects (measured, reviewer probe)

1. **Discovery does not recurse and misses naming conventions.**
   - A test in a new subdirectory of a scanned root (`sub/test_new.py`) → no problems reported.
     This is not hypothetical: `ops/roles/` already forced one manual SCAN addition during this
     very job; the next subdirectory repeats the silent skip.
   - `new_test.py` (pytest's other standard suffix) → no problems reported.
   - `kit/` scan prefixes are `('selftest', 'test_')` — no `check_`, although unit dirs scan
     `check_` and kit already contains `check_set.py` (a bpy admitted-session proof, currently
     neither in CHECKS nor EXCLUDED) and `check_expect.py` (helper proven by selftest_checks).
     A new `kit/check_*.py` test would silently skip CI.
   - The docstring claim "a new test can never silently skip CI" is therefore false as written.
2. **Freshness hashes argv[1] only, not the local code a check executes.**
   Live hash keys include the wrapper scripts but not the modules they import:
   `unit1-build/compare_gen_fix1.py` (imported by selftest_compare_gen),
   `unit1-build/set_expose_compare.py`, `origin-grid/stability/motion_audit.py` and
   `camera_lookback.py`, `ops/drift_check.py` — all absent from `freshness_hashes()`.
   Probe: a fake check importing `helper.py`; edit the helper after a PASS record →
   `check_fresh` still returns `(True, 'kit CI PASS, fresh')`. Editing the compare/audit logic
   itself after a green run would not trip the Blender gate — the same class of hole as the
   original flag (editing a check script), one import deeper. The docstring claim "every script
   a check runs" / "everything a CI PASS vouches for" is false as written.

## Right way (redo CI-CHECKS-COMPLETE-2)

1. Discovery recurses the declared roots, pruning `backup_src`/`scratch`/`__pycache__`, and
   covers `test_*.py`, `*_test.py`, `selftest*.py`, `check_*.py` in every root including `kit/`
   (exclude `kit/check_set.py` as a bpy proof and `kit/check_expect.py` as a helper covered by
   selftest_checks, with accurate reasons). Prove: nested fake, `*_test.py` fake and kit
   `check_` fake all flagged; live discovery clean; stale/both-listed exclusions still fail.
2. Freshness hashes transitive local inputs each check executes (local import closure or
   declared inputs per check), not argv[1] only. Prove: helper edit after PASS refuses;
   live keys include compare_gen_fix1, set_expose_compare, motion_audit, camera_lookback and
   drift_check.
3. Docstring claims match the measured scope exactly.
4. Still no full suite beside the render; each test alone under cpu.lock. The post-render green
   run re-baselines the record (hash keys already changed once; current record is FAIL anyway).

## Register

- REV-CI-CHECKS-COMPLETE done with `review_verdicts: {"CI-CHECKS-COMPLETE": "shortcut"}`.
- CI-CHECKS-COMPLETE stays code-done (not done) until the redo passes re-review.
- New jobs: CI-CHECKS-COMPLETE-2 (redo), REV-CI-CHECKS-COMPLETE-2 (re-review, depends on redo).
- Lesson added to `worker_ops` SKILL.md (completeness asserts prove claimed scope; discovery
  recurses and covers naming conventions; freshness hashes executed inputs).
