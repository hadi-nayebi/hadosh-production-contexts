# REV-SYS-HADI-WAIT-CORRECTIVE-UNBLOCK

Verdict: right way, no must-fix.

## Critical list covered

- Real product, re-run by reviewer: from PROJ
  `python3 work/sys-hadi-wait-corrective-unblock/probe.py` PROBE PASS 28
  FAIL 0; from OPS `python3 test_corrective_wait_unblock.py` enumeration
  cells 18, checks pass 47 fail 0, catalogue mutants
  missing_vs_empty 29, proof_not_content_bound 4, enum_and_spelling 21,
  set_equality_both_ways 9. Probe-before evidence (pre/ jobsdb.py):
  PASS 4 FAIL 24, so the known-bads failed before and refuse now.
- Both corrective jobs unblocked live: SYS-STALEHOLD-HADI-WAIT and
  SYS-DAILIES-HADI-WAIT scheduled, depends_on [], corrects_finding
  {STALEHOLD/DAILIES, waiting_on_job LOCK-U3} (reviewer census.log).
  They run during the Hadi wait; Ravi launches them.
- Film/between-units dependents untouched: LOCK-U3 open dependents 19,
  corrective dependents 0, non-corrective 19 (builder census and
  reviewer census agree; jobs total 1416 at review time).
- Closure refusal by name: direct, transitive (one and two hops),
  comma-string, padded, legacy depends, unknown/malformed closure
  dependency all refuse naming the chain; film and unrelated jobs
  depending on the lock accept; done lock satisfies; superseded or
  non-waiting target refuses. Gate reads dependencies as focus._deps
  does (depends_on else legacy depends, comma string), stricter on
  padded list entries (stripped before matching).
- Weakening refused: removing or retargeting a recorded well-formed
  declaration while the closure still reaches the recorded waiting job
  refuses; repair clearing the closure passes; grandfathered offender
  launch refuses, unrelated edit passes, jobsdb check names it
  (live check: OK 1416 jobs, no corrective offender named).
- Diff vs pre/ confined to the gate + update() wiring + check naming
  in OPS jobsdb.py (additions only), one CI check row + tier + CI-TIERS
  row (report tier), one worker_ops lesson line. Nothing in front of
  Blender, draft or delivery; register logic only.
- Consumer suites: census/prose evidence pass; long-job and
  code-done-review failures are pre-existing fixture debt with identical
  counts pre/post per builder logs, owners named there.

## Unseen spellings (reviewer plants, plants.log PLANTS PASS 9 FAIL 0)

Census (census.log): claimed set corrects_finding / waiting_on /
depends_on / depends; similar keys outside it count_outside 9, all
timestamp_corrections (unrelated). Live waiting_on values: 'hadi' x1;
depends_on shapes list 1058, absent 358; legacy depends carriers 98.
Plants the builder did not contain, all refused by name through the
real write edge: camelCase waitingOnJob key, lowercase waiting_on_job
lock-u3, NBSP-padded dependency, semicolon-joined dependency,
zero-width-space rule (still declares, dependency refuses),
empty-string dependency, lowercase rule dailies (still declares),
declaration on a film job, waiting_on=HADI uppercase on the lock.

## Archive (2 rows, dropped with reason)

1. Grandfathered offender scheduled -> code-done is not refused by
   this gate (plants.log function probe). No live offender exists
   (census corrective dependents 0, check names none) and every
   creation path refuses, so no real input reaches it; code-done entry
   separately requires a registered review and evidence.
2. Deleting a corrective job outright, or rename + undeclared
   re-register, evades the gate. Same family as the builder's named
   undeclared-corrective limit (accepted on census evidence);
   deletion is visible work debt, not silent wrong data.

Named limits accepted on builder evidence: undeclared corrective job
not recognised (structural declaration, worker_ops lesson names it at
registration); removing waiting_on from the lock is STALEHOLD's read;
rule name not validated against drift vocabulary (guard keys on
waiting_on_job; reviewer lowercase/zero-width plants still refuse).
