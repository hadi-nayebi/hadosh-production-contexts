# REV-CI-RUNNER — review of SYS-CI-RUNNER (kit/ci.py)

Reviewer: REV-CI-RUNNER, Dec 25, 2026 ~03:00 EST. No Blender, no full suite (Unit 1 render running);
every probe run alone under `render-slot/cpu.lock`, nice 15. Scratch: `work/ci-scratch/revci/probe.py`.

## Verdict: right way

One command runs every plain-Python self-test, records the result with a SHA-256 of every kit file,
and Blender launchers refuse to start unless the last kit run passed on exactly the code now on disk.
That is professional continuous integration scaled to one machine: Fowler's "one automated
self-testing build" that fails fast and stops the line (martinfowler.com, Continuous Integration);
Humble & Farley's fast commit stage gating what follows (Continuous Delivery). The builder cited
both; my own check agrees. No git repo exists, so content hashes are the right freshness key —
stronger than mtime, which an edit-then-restore or a touch would fool.

## What I verified (measured, not read from the checkpoint)

- **Check list is complete for its scope.** 23 checks: 18 kit, 5 ops. Every plain-Python self-test
  in kit/ is listed; the 7 kit self-tests not listed all `import bpy` (selftest, arrows, asset_place,
  eval_state, labels, origin_grid, test_unit1_regression) and correctly stay in the admitted Blender
  session, as the docstring says.
- **Freshness gate bites.** Probe on a scratch kit copy: PASS + matching hashes → fresh; one edited
  kit file → refused naming the file; recorded FAIL → refused. Live: `ci.py --require` today exits 1
  ("last kit CI verdict is FAIL") — ci-last.json is the 02:34 run whose compare-gen failed on the
  since-fixed scratch clash, so the gate correctly keeps Blender sessions out until a green run
  after the render. Fail-closed is the right default.
- **Mid-run edits fail the run.** Start/end hash compare; a kit edit during the run forces FAIL, so
  CI never vouches for code it did not test. Proven live twice per the job record.
- **Serial-under-render is the right response to a measured fault.** 02:37: parallel checks beside
  the render slowed it 8.5 → 13 s/frame; nice did not protect it on 1.5 cores. ci.py now detects a
  Blender render from /proc (probe: `render_running_now: True` while the Unit 1 render runs) and
  runs one check at a time under cpu.lock, so at most one CPU-heavy worker process sits beside the
  render. `--parallel` override exists and is documented "never while a render runs".
- **Per-check timeouts, exit 1 on any FAIL, per-check PASS/FAIL + wall time, longest-first in
  parallel mode** (wall ≈ slowest check). Scratch under work/, never /tmp. ci-last.json written
  atomically (tmp + os.replace). An ops-only run keeps the last kit record instead of erasing it.
- **Launchers really call it:** build_unit.py `ci.require_fresh()`, run_u2_dump.sh and
  run_u1_gen_proof.sh `kit/ci.py --require` with exit 3 before Blender starts.

## Flags (follow-up registered, none changes the verdict)

1. **Hash scope is kit/*.py only, but 5 of the 18 "kit" checks live outside kit/** (unit1-build
   compare/set-expose, unit2-build check_fades/export/check_dump/look-auto, origin-grid motion
   audit). Editing one of those check scripts after a green run would not trip the freshness gate.
   The kit code itself is fully covered, so the gate still protects what Blender runs; hash the
   check scripts too for completeness.
2. **The check list is hand-maintained and already behind:** three ops tests written after ci.py
   (test_strip_counter 02:40, test_headline_watchable 02:50, test_verdict_per_job 02:51 EST) are
   not in CHECKS, so CI never runs them. Same failure mode as any hand list; add them, and consider
   a discovery assert (every ops/test_*.py and kit/selftest_*.py without bpy is listed or named
   excluded) so the next new test cannot silently skip CI.
3. **Two CI runs at once** share ci-last.json.tmp; last writer wins. The kit record is preserved on
   ops-only runs, so the worst case is a stale-but-hash-checked record, not a false PASS. A lock
   file around write_last would close it; low priority.
4. Full green run + `--require` still deferred until the Unit 1 render finishes (by design; the
   gate refusing today is the system working, not a defect).

Follow-up: CI-CHECKS-COMPLETE (build/system, 8 min) — add the 3 ops tests, hash the non-kit check
scripts, discovery assert. SYS-CI-RUNNER → done, right way.
