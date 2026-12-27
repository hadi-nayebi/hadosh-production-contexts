# SYS-HADI-WAIT-CORRECTIVE-UNBLOCK

The corrective jobs for the waiting-on-Hadi findings depended on the
very wait causing them: SYS-DAILIES-HADI-WAIT and
SYS-STALEHOLD-HADI-WAIT both had depends_on naming LOCK-U3, so the
fix could not run until Hadi locked, and DAILIES and
STALEHOLD:LOCK-U3 repeated every dashboard. Census before
(census-before.log): LOCK-U3 open dependents: 21, corrective
dependents: 0 declared, because no declaration existed; the other
dependents are film and between-units jobs whose lock dependency is
legitimate under the pipeline freeze.

## Known-bad first

From PROJ `python3 work/sys-hadi-wait-corrective-unblock/probe.py`
against the pre-fix gate (probe-before.log, pre/ holds the pre-fix
jobsdb.py): PROBE PASS 4 FAIL 24 -- a corrective job depending on
the waiting lock, transitively, by comma string and by padded
spelling, every malformed corrects_finding shape, and every
malformed depends_on shape were all accepted unnamed.

## Fix

A corrective job declares itself structurally, never by task prose:
corrects_finding = {"rule": <drift rule>, "waiting_on_job": <id of
the job whose Hadi wait causes the finding>}. OPS jobsdb.py gains
the corrective-job unblock gate (diff vs pre/ is additions only:
the gate, its update() wiring, and its jobsdb check naming):

- Registering, launching, or editing into a corrective job whose
  dependency closure (depends_on transitively, read as focus._deps
  reads it, legacy depends field included) reaches the waiting job
  while it is still waiting (waiting_on set, not done) refuses by
  name, naming the chain. The fix runs during the wait.
- Film-dependent and between-units jobs carry no declaration and
  keep their lock dependency. A done lock satisfies the dependency,
  so the declaration stays valid history.
- A declaration naming a non-waiting or superseded job, a malformed
  declaration, and a malformed or unknown dependency inside a
  corrective closure refuse by name: the closure cannot be proven
  clear.
- Removing or retargeting a recorded well-formed declaration while
  the closure still reaches the recorded waiting job is weakening
  and refuses (strength is the recorded shape, never current
  validity); repair that clears the closure stays allowed.
  Grandfathered offenders pass unrelated edits and jobsdb check
  names them; done/superseded history is never refused. Register
  logic only: never a Blender/draft gate, never an order to lock.

Both live corrective jobs are unblocked through jobsdb in the same
job: depends_on cleared, corrects_finding recorded (DAILIES and
STALEHOLD, both waiting_on_job LOCK-U3), and their task text now
says they run during the Hadi wait, not between units. Census after
(census.log): LOCK-U3 open dependents: 19, corrective dependents:
0, non-corrective dependents: 19 -- the film and between-units
dependents keep their dependency untouched. Ravi launches the two
corrective jobs in the next system slots; this job does not launch
them.

The new test is classified in the same job (kit/ci.py CHECKS and
TIERS, kit/CI-TIERS.md row, report tier), and the lesson is folded
into worker_ops with its skills-audit judgment the same hour.

## Proof

From PROJ `python3 work/sys-hadi-wait-corrective-unblock/probe.py`
(probe.log, re-run probe-rerun.log diff-empty): PROBE PASS 28
FAIL 0.
From OPS `python3 test_corrective_wait_unblock.py` (test.log):
enumeration cells: 18 (target waiting lock / other held / done, by
purpose corrective / film / unrelated, by depends target / none),
checks pass: 47 fail: 0, ALL PASS, catalogue mutants
missing_vs_empty 29, proof_not_content_bound 4, enum_and_spelling
21, set_equality_both_ways 9, survivors allowed by name with
reasons in the test, live recount: no corrective job depends on
LOCK-U3 and both corrective jobs unblocked.
From PROJ `python3 kit/test_ci_tiers.py` (ci-tiers.log): ALL PASS.
Consumer gate suites test_census_evidence and
test_prose_count_evidence pass beside it (their logs beside this
README). test_long_job_split and test_code_done_review_entry fail
on pre-existing fixture debt (hold-fixture owner
SYS-HOLD-FIXTURE-TESTS; prose-evidence fixtures) with identical
failure counts against the pre-fix jobsdb.py and the live one
(consumer-long-job.log, consumer-code-done-review.log).
From OPS `python3 review-method/archive_report.py --check`
(archive-check.log): rc 0, escapes 2.
From OPS `python3 jobsdb.py check` (jobsdb-check.log): OK, only
pre-existing residue named not rewritten, no corrective offender
named.

## Named limits

- A corrective job that never declares corrects_finding is not
  recognised as corrective: purpose is declared structurally, never
  read from task prose (a prose spelling list is the failure class
  this replaces). Consumer evidence: the live census names every
  open dependent of the waiting lock, and the two known corrective
  jobs now carry the declaration; a future corrective job
  registered without it is the registering worker's omission, the
  same shape as preview_delivery and render_kind. No must-fix:
  nothing Hadi sees is wrong, no rule of his is broken, and the
  declared shape cannot feed wrong data downstream. Disposition:
  dropped with reason; the worker_ops lesson names the declaration
  at registration time.
- Removing waiting_on from the lock job itself is not this gate's
  read: that edit makes the lock ready-shaped, which STALEHOLD and
  the lock record itself judge. Live census: waiting_on values
  hold exactly the one held lock. Disposition: dropped with reason.
- The rule name inside corrects_finding is not validated against
  the drift rule vocabulary; the guard keys on waiting_on_job, so a
  respelled rule still declares and still refuses. Disposition:
  dropped with reason, probed in the catalogue survivors.
