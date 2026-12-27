# SYS-PROSE-COUNT-DRIFT — evidence

Dec 26 2026. SKILL GAP `new: prose count drift`: census.log prints
`prose count drift rows 7`, every row dropped (rows 1, 148, 207,
208, 209, 213, 215 in census.log). Birthplace: evidence prose is
hand-written beside the stored logs; `code_done` derived claims
bind whole tokens to logs, README/report counts did not, so prose
drifted from the numbers the evidence proves (README 48 rows vs
log 46; report 6 vs table 7; census 1352 drifting as siblings
land).

## Fix (structural, register write edge)

`prose_count_problems` in OPS jobsdb.py, wired into `update()`
beside the code-done gate. A build/research job entering code-done
(or done skipping code-done) records `prose_count_evidence`:
claim `none` with a reason, or the evidence prose files with
their stored logs and named exemptions. Every digit-bearing token
in each declared file (the code_done grammar `_claim_numbers`:
hashes/identifiers/paths already exempt, fraction/dimension/
count-joined tokens bind whole) must be printed whole in one of
its logs or exempted by name with a reason (date, standards
constant); unbound tokens, stale/duplicate/reasonless exemptions,
padded paths and missing files/logs refuse by name. Valid record
monotonic; re-typing in the entering edit cannot evade; history
passes unrelated edits. Skill lines in worker_build (code-done
gate section) and worker_research, where builders read them
before code-done. New test classified report tier in kit ci.py
and CI-TIERS.md in the same job.

## Proof

Known-bad first, live rows replayed through jobsdb.update on temp
registers, from PROJ `python3 work/sys-prose-count-drift/probe.py`:
probe-before.log `PROBE PASS 4 FAIL 7` (unbound 48, unbound 6,
absent record build/research, reasonless none/exemption and stale
exemption all accepted); after, probe.log `PROBE PASS 11 FAIL 0`.
Gate suite from OPS `python3 test_prose_count_evidence.py`:
test.log `enumeration cells 68`, `catalogue mutants: 94
survivors allowed by name: 8`, `ALL PASS
test_prose_count_evidence`. Consumers: test-code-done.log
`FAILURES: none` (factory carries the prose record; research
accept case renamed), test-ci-tiers.log `ALL PASS`.
test-spelling.log has a pre-existing failure not from this job:
live unseen-spellings rows since baseline grew past the count its
test pins (sibling archive growth; owner is the unseen-spellings
job, named here not fixed). Census from PROJ
`python3 work/sys-prose-count-drift/census.py`: census.log
`prose count drift rows 7`, `jobs with prose_count_evidence 0`
before this job records its own. Baseline for canonical key
`new prose count drift` recorded in gap-baselines.json in the
same job. Diff vs pre/ confined to the prose gate in jobsdb.py,
the two consumer-test accept cases, ci classification and skill
lines (sibling hunks in jobsdb.py/ci.py landed during this job
are not this edit).

## Named limits

- Semantic group summary with no digit token (row 207, leaders/
  models clear covering fewer meshes than the words claim): the
  gate binds counts, not coverage words; must-fix c is absent for
  count binding and coverage is the review census critical item.
  Disposition: SYS-CENSUS-NEARMISS-UNNAMED (scheduled) owns the
  census-universe half; lesson already in worker_research.
- Register task-text prose (consumer text written into another
  job) is not a declared file and is not scanned; a false claim
  `none` or an omitted prose file is an explicit attestation the
  reviewer catches against the evidence dir, never a silent skip.
  Census: census.log `jobs with prose_count_evidence 0` before
  this job, so no live record yet relies on the attestation.
- Token printed in a log is presence, not derivation proof; the
  reviewer re-runs the stored command (rule 1), as with code_done
  derived entries.
- Census counts bind at code-done against the log stored then;
  prose claiming a live count after sibling jobs land drifts
  again, so census prose states its as-of moment (rows 209, 213).
- Review/ops/publish prose is not gated: every live row was
  build/research evidence prose, and review close already carries
  the spelling/shape evidence gate.
