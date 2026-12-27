# SYS-ESTIMATE-REBASE-REPEAT-2 — redo of shortcut (chunk+round family key)

Must-fix from REV-SYS-ESTIMATE-REBASE-REPEAT: `estimate_family` did not
strip chunk+round combined — `U3-REBIND-C01-BEAD-2` keyed
`U3-REBIND-C#-BEAD-#` but `U3-REBIND-C05-BEAD` keyed
`U3-REBIND-C#-BEAD`, so a round-2 redo of a chunk job never keyed
with its chunk siblings and a stale est registered unrefused.

## Known-bad first
From OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-estimate-rebase-repeat-2/probe.py`
before the fix (`before-probe.log`, rc 1, 5 FAIL): chunk+round keyed
apart from chunk-bare (both `U3-REBIND-C0n-BEAD-2` and
`DAILY-U3-C1-2` shapes), stale chunk+round candidate
`U3-REBIND-C03-BEAD-2` est 30 after C01 actual 37.4 named by
nothing and ACCEPTED at register.

## Change
- `hidden_files/ops/jobsdb.py` `estimate_family`: append `-#` unless
  already trailing (was: append only when no `#` anywhere), so bare,
  chunk and chunk+round spellings all key together. Comment updated.
  Diff vs `pre/` confined to that line + comment.
- `hidden_files/ops/test_estimate_rebase.py`: combined spellings in
  family cases (chunk+round = chunk-bare, chunk-at-end+round,
  REV-/unit still distinct), two transition cases (register stale
  chunk+round redo refused by name; rebased passes), catalogue
  `gate_ok` family string updated to `U3-REBIND-C#-BEAD-#`.
- `work/sys-estimate-rebase-repeat/census.py`: private `fam()` /
  actual / stale logic deleted; imports `jobsdb` and uses
  `estimate_family`, `estimate_rebase_problem`, `_job_actual_min`
  (gate's own definitions, one source).

## Proof
- Probe after (`after-probe.log`, rc 0, PROBE PASS): all combined
  spellings key together, REV-/unit/CHUNK still distinct, stale
  chunk+round named by predicate and refused at register naming
  sibling/actual/remedies, rebased chunk+round registers clean.
- From OPS `python3 test_estimate_rebase.py` (`after.log`): ALL PASS,
  108 PASS lines, enumeration 48 cells, live named [], known-bad
  catalogue every shape fails or is named.
- From OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-estimate-rebase-repeat/census.py`
  (`census-after.log`): 1307 jobs, 182 families with 2+ members
  (gate definition; the old private copy quoted 72), 0 open stale
  siblings by the gate predicate, rebind actuals
  37.4/33.2/57.1/52.0/51.7 unchanged.
- From OPS `python3 jobsdb.py check` (`check.log`): OK 1307 jobs,
  123 requests, no estimate-rebase / stale-sibling naming line;
  only pre-existing residue named.
- Consumers (`consumers.log`, under cpulock, waited 212.0 s):
  test_estimate_rebase, test_code_done_review_entry,
  test_finished_at_on_done and kit/test_ci_tiers ALL PASS rc 0;
  jobsdb check rc 0. test_redo_chain rc 1 on one live-register
  shape only (`redo-chain.log`): this job's copied `reviews: []`
  is a malformed reviews target list — removed in the code-done
  register edit; re-run after it ALL PASS rc 0
  (`redo-chain-after.log`), jobsdb check OK 1311 jobs
  (`check-after.log`).
- Derived re-runs right before code-done: census and probe
  re-run, diffs vs stored logs empty (`census-rerun.log`,
  `probe-rerun.log`).

## Named limits
- Round suffix stays 1-99 no leading zero and chunk token 1-2
  digits (redo_chain boundary, unchanged): `…-BEAD-123` or
  `…-C123-…` keep their number and key apart. Live census above
  shows no such sibling pair stale today (0 open stale by gate
  predicate over all 1307 jobs); a future 3-digit round would be a
  new spelling class, disposition dropped-with-reason (same
  boundary the review accepted for OPS-RULES-0155 / U1-ARC-123).
- Parallel siblings, no drift rule, rename evasion, est_basis:
  accepted named limits from round 1, unchanged.
