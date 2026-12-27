# REV-SYS-CODEDONE-COPIED-RECORD-BIND

Verdict: shortcut, 1 must-fix group.

## Must-fix (c: feeds wrong data downstream; claim_proof known_bad)
A copied record still enters code-done with zero entries of this job's
own, three shapes (plants.py/plants.log, through jobsdb.update on temp
registers):
1. Bound pure copy, zero new entries: ACCEPTED. The own-evidence check
   runs only when recorded entries do not bind (`hist` non-empty), so
   a deep-copied record whose entries happen to bind enters unchanged.
   README/skill claim "a copied record alone never enters code-done"
   is false for this shape.
2. Unbound copy + duplicate of a copied hostile entry appended in the
   entering edit: ACCEPTED. Any new entry skips the hist/own check
   (`if new_derived or new_hostile`), and a duplicate hostile binds
   nothing, so the live U3-COMPARE-HARDEN-2 shape reaches code-done
   with zero own evidence by duplicating one of its 7 hostile rows.
3. Unbound copy + hostile entry copied from a third job: ACCEPTED,
   same skip; new-to-this-record is not own.
Redo scope exactly: at entering, the own-evidence floor is judged on
the whole after-record (new entries count only if present in no other
job's record and not duplicates of recorded entries), bound or
unbound history alike; known-bad first with these three plants plus
controls (unbound pure copy refuses, own hostile accepts, new
scheduled unbound copy refuses). Lesson written into worker_build
code-done gate paragraph same hour.

## Covered right way
- Known-bad first stands: probe re-run diff-empty vs probe-after.log
  (PASS 22 FAIL 0); counts.py re-run prints before PASS 11 FAIL 11,
  after PASS 22 FAIL 0, test-evidence PASS 141 FAIL 0.
- Census re-run: register growth only (1348 -> 1351 jobs, dict
  records 107 -> 109); U3-COMPARE-HARDEN-2 held derived 4 hostile 7
  bind problems 4, record identical to round 1; open non-build with
  record none. Own census: identical-record groups in live register
  = 1, [U3-COMPARE-HARDEN, U3-COMPARE-HARDEN-2] (plants.log).
- First recording binds: new scheduled unbound copy, first record
  unbound/string/silent/empty-no-reason refuse by name (builder
  probe C/D/J/K/L/M; own plants code_done None/string then unbound
  record also refuse).
- Transition binds only new derived entries; own bound/hostile
  appended same edit or earlier enters (probe A/B/N/S/U); copied
  entry removal still refuses (probe O); legacy close kept (Q).
- Gate suite re-run under cpulock: test_code_done_evidence PASS 141
  FAILURES none. jobsdb check OK 1351 jobs, only pre-existing
  residue named.
- Named limits accepted on builder rule-12 evidence (own-evidence
  floor not sufficiency, shared evidence, source deletion, non-build
  retype, legacy string, log history), except the bound-copy claim
  above, which was named as closed and is not.

## Archive
1 row dropped (see review-archive.jsonl): census.log counts drift by
register growth between builder run and review; consumer is the
identical-record line, which re-derived unchanged.
