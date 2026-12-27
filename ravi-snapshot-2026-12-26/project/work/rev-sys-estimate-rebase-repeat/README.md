# REV-SYS-ESTIMATE-REBASE-REPEAT — verdict: shortcut (1 must-fix)

## Must-fix (c: feeds wrong data downstream — a stale estimate launches)
Family keying does not strip chunk+round combined: estimate_family
('U3-REBIND-C01-BEAD-2') = 'U3-REBIND-C#-BEAD-#' but
estimate_family('U3-REBIND-C05-BEAD') = 'U3-REBIND-C#-BEAD', so a
round-2 redo of a chunk job never keys with its chunk siblings and a
stale est registers/launches unrefused (plants.py 'fam chunk+round'
FAIL; all other plants PASS). Task claim: family = chunk/round suffix
stripped. Live census: 54 chunk ids, 0 chunk+round today — the shape
is the claimed enumeration's own combination (redo rounds are live:
181 gate families with 2+ members), not an invented spelling.
Redo scope: normalise the family key so bare/chunk/chunk+round all
key together (e.g. append '-#' unless already trailing), add the
combined spelling to test_estimate_rebase.py family cases, and make
census.py use the gate's family definition (its private fam() splits
bare vs round: quoted '72 families' vs gate-definition 181; the
'0 open stale' conclusion itself verified true by gate predicate
directly, named [] and running stale []).

## Covered, right way
- Known-bad first stands: before.log C03 est30 after C01 37.4
  ACCEPTED pre-change; after-probe.log refused by name naming
  sibling/actual/both remedies.
- Derived re-runs identical: from OPS `python3 test_estimate_rebase.py`
  ALL PASS 0.57s (test-rerun.log, diff vs after.log empty modulo
  blank line); census re-run stale 0, rebind actuals
  37.4/33.2/57.1/52.0/51.7; `python3 jobsdb.py check` OK 1305 jobs,
  no estimate-rebase naming line.
- Own plants (plants.py/log): family C1=C01, bare=round2, REV/unit
  distinct, 0155/C123 kept; ratio exactly 1.5 disarmed; est==actual
  passes, 37.3 named; reason exempts; register stale held refused,
  rebased clean; held->running/scheduled refused; unrelated edit
  passes; lower-while-stale refused; raise-while-stale passes;
  sibling finishing same edit does not block, then named by check;
  reason removal refused; done never refused; hostile shapes no crash.
- Diff vs pre/ confined to estimate-rebase section + 2 wiring lines;
  CI classification report-tier in ci.py/CI-TIERS.md.
- Consumers: test_long_job_split/test_started_kind_gate failures
  identical live vs pre/jobsdb.py (45/11 FAIL lines, diff empty;
  *.live.log/*.pre.log) — pre-existing, owner SYS-HOLD-FIXTURE-TESTS
  (its ALL-PASS done-when also covers the finished-at fixture fails).
- Named limits accepted on rule-12 evidence, not re-archived:
  parallel siblings, no drift rule, rename evasion, est_basis.

## Archive (2 dropped, --check rc 0)
- Last sibling within 1.5x disarms even when candidate est < its
  actual (est30 vs actual50/est40 passes): task trigger is a finish
  over 1.5x; aim floor (half last actual) still met.
- est_rebase_reason 'a          b' passes the 12-char floor: same
  floor as long_reason/hold reasons register-wide; no live instance.
