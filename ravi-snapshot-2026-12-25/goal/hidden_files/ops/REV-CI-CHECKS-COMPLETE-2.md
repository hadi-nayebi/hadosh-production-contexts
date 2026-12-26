# REV-CI-CHECKS-COMPLETE-2 — re-review of CI-CHECKS-COMPLETE-2 and CI-CHECKS-COMPLETE (kit/ci.py)

Reviewer: REV-CI-CHECKS-COMPLETE-2, Dec 25, 2026 03:30–03:34 EST. No Blender, no ffmpeg, no
full suite (Unit 1 render running); every test run alone under `render-slot/cpu.lock`, nice 15.
Builder probe: `work/ci-scratch/ci-checks-complete-2/probe.py` (rerun, ALL PASS).
Prior reviewer probe: `work/ci-scratch/rev-ci-checks-complete/probe.py` (rerun).
This reviewer's probe: `work/ci-scratch/rev-ci-checks-complete-2/probe.py`.

## Verdicts

| Job | Verdict | Status |
|---|---|---|
| CI-CHECKS-COMPLETE-2 | **right way** | done |
| CI-CHECKS-COMPLETE | **shortcut (superseded)** by CI-CHECKS-COMPLETE-2 | superseded |

Both defects from REV-CI-CHECKS-COMPLETE are closed, measured live and on fakes, and the
docstring now states exactly the scope that is proven. The remaining edges I probed (below)
have no live instance and sit outside the docstring's stated scope; they are flags with a
scheduled follow-up, not a shortcut — unlike the first version, whose holes were live
(`kit/check_set.py` unlisted, `compare_gen_fix1.py` unhashed).

## Professional practice (independent research)

- Fowler, "Continuous Integration": the build is self-testing with a comprehensive suite;
  green must mean confidence no significant bug is present
  (https://www.martinfowler.com/articles/originalContinuousIntegration.html).
- pytest discovery recurses into directories (unless `norecursedirs`) and collects both
  `test_*.py` and `*_test.py`
  (https://docs.pytest.org/en/9.0.x/explanation/goodpractices.html#test-discovery). This
  project adds `selftest*.py` / `check_*.py`; covering all four in every root, recursively,
  with named pruning, is the same method extended to local naming.
- Bazel keys cached results on a hash of the action's inputs; the input set must be the set
  that can change the output (https://bazel.build/versions/7.7.3/basics/distributed-builds).
  Hashing each check's transitive static local import closure (plus `.py` path literals for
  dynamic loads) is that principle at this scale; the docstring names what is not hashed
  (computed paths with no literal, non-Python inputs), so the PASS vouches for a stated set.

## Evidence (measured)

- Live: 29 checks (18 kit, 11 ops), `discovery_problems() == []`, 84 freshness hash keys
  (64 before the redo, +20 transitive, none lost). Required keys present:
  `unit1-build/compare_gen_fix1.py`, `unit1-build/set_expose_compare.py`,
  `origin-grid/stability/motion_audit.py`, `origin-grid/stability/camera_lookback.py`,
  `ops/drift_check.py`, plus `ops/jobsdb.py`, `kit/check_expect.py`, `kit/ci.py`.
- Discovery fakes flagged: nested `sub/test_new.py`, deep `sub/deep/check_deep.py`,
  `new_test.py` (`*_test.py`), kit-style `check_new.py`, `selftest_new.py`, top-level
  `test_top.py`; pruned `scratch/`/`backup_src/`/`__pycache__/` not flagged; stale exclusion
  and both-listed still fail. A root may add patterns, never narrow below the canonical four.
- Exclusions accurate: every EXCLUDED file exists; all but `kit/check_expect.py` really
  import bpy (checked by reading each file); `check_expect.py` is the helper proven by
  `kit/selftest_checks.py`, as its reason states. `kit/check_set.py` is now named-excluded.
- Freshness fakes: transitive helper (`helper2.py`, two imports deep) edit after a PASS
  record refuses; dynamic `.py`-literal load edit refuses; the pre-fix `ci-old.py` misses
  the nested/suffix fakes and passes the helper edit (known-bad reproduced).
- Gate stays fail-closed: live `kit/ci.py --require` exits 1 on the stale FAIL record.
  Full suite correctly not run beside the render; the post-render green run re-baselines
  the record (hash keys changed; current record is FAIL anyway).

## Flags (verdict unchanged; follow-up CI-FRESHNESS-EDGES scheduled)

Probed, no live instance today, outside or at the edge of the docstring's stated scope:
1. `import pkg.sub` / `from pkg.sub import Y` hashes `pkg/sub.py` but not `pkg/__init__.py`,
   which Python executes. No `__init__.py` exists in any scanned/check tree today
   (`from pkg import sub` does hash it). Include parent package `__init__.py` files in
   `_resolve_module` results.
2. `importlib.import_module('helper')` (literal module name, no `.py` path) is not hashed.
   Live `__import__` use is stdlib-only (`kit/audio.py` imports `os`). Hash literal
   `import_module`/`__import__` names resolved like imports, or state the exclusion.
3. A `.py` file passed as a check argument beyond argv[1] is not hashed (only the check
   script and its closure are). No live check does this (presence fixtures are `.py.bak`,
   inside the stated non-Python exclusion). Hash `.py` argv entries in CHECKS.
4. Discovery does not follow symlinked directories (`os.walk` default); a test under a
   symlinked subdir of a root would skip. No symlinks exist in the scanned roots today.
   Follow links with a cycle guard, or state the exclusion in the docstring.

## Register

- REV-CI-CHECKS-COMPLETE-2 done with per-job `review_verdicts`:
  CI-CHECKS-COMPLETE-2 right way (done), CI-CHECKS-COMPLETE shortcut (superseded).
- Follow-up CI-FRESHNESS-EDGES (build/system, scheduled) for the four flags above.
- Still owed after the Unit 1 render: full green `python3 kit/ci.py`, then `--require`,
  before the Unit 2 dump (ci-last.json is stale FAIL; gate correctly refuses until then).
