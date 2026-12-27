# SYS-AUDIT-ADMISSION-FILM-USE — audit admission needs a named film use

Cause: two straight audit-only windows with no film built; audits
were admitted with no named film consumer (register evidence on the
job; Hadi asked whether time and usage were being wasted).

Fix at the source, at the jobsdb write edge (`audit_admission_problems`
in OPS/jobsdb.py, wired into `update()` after the register entry
gate; `audit_admission_issues` named by `jobsdb check`): a video
research job whose id contains AUDIT entering running or code-done
refuses by name unless `film_use` is exactly
`{"consumer": ..., "element": ...}` where consumer is the exact id
(>= 12 chars, unpadded) of an existing register job that is not the
audit itself, not done/superseded, not a review, not another video
research audit, and a build/publish job or a GEN job (the
U4-GEN-INPUTS shape), and element names the film element or
decision it changes (>= 12 stripped chars). Scheduled registration
stays open; done/superseded history is never rewritten; non-audit
research and system jobs are unaffected; weakening a valid film_use
while running/code-done refuses; a job edited into the gated class
while already running/code-done is entering it; consumer deleted or
finished in the same edit refuses. The gate sits only on the
register transition, never in front of Blender or a draft delivery.
The scope predicate `_is_video_research_audit(j, d)` is shared with
the judged-dimensions gate landed beside this job.

Known-bad first: before.log (probe on the old code: audit with no
film_use entered running and code-done clean), probe.log after
(cases=7 fails=0). Enumeration test OPS/test_audit_admission_film_use.py,
classified in kit/ci.py CHECKS + TIERS (report) + kit/CI-TIERS.md
in the same job: test.log ALL PASS fails=0, rerun.log diff-empty
against test.log. Known-bad shape catalogue over the film_use
predicate: shapes=17, surviving mutants are element free-prose
wording only, each allowed by named label with reason in the test;
not-applicable shapes named there with the reason (film_use is two
strings; no numeric/timestamp/matrix/span field exists).

Live census (census.py -> census.log): video research AUDIT
total=73, status done=73, open=0, film_use_present=0,
gate_issues=0; census source=73 judged=73 named_unjudged=0
difference=0. No live job is refused or rewritten by this gate.

Consumer checks: test_rework_gate.py ALL PASS
(consumer-rework.log); kit/test_ci_tiers.py ALL PASS
(ci-tiers.log); jobsdb check rc 0 (jobsdb-check.log, only the
pre-existing long-job residue line). test_code_done_review_entry.py
fails on the pre-existing prose-count gate (consumer-codereview.log;
no failure names the audit admission gate) — not this job's change,
named here so the reviewer does not re-derive it.

Named limits: entering done directly from scheduled is outside
this gate's boundary — not a launch; the code-done review/evidence
gates judge that path for build/research, and must-fix (a)/(b) are
absent because nothing reaches Hadi's screen or a later build from
a scheduled-to-done audit with no consumer named... except its
findings could still be read informally; disposition: dropped with
that reason, the admission point is the launch. A research
consumer that is not a GEN job refuses; name the build or GEN job
the audit ultimately feeds — a spec-inventory intermediary is not
a film use. film_use.element meaning is free prose judged at
review; the gate binds presence, exact consumer identity and
length only. An audit spelled without AUDIT in its id is
outside the class by the task's own definition; register
convention (AUDIT in the id) is what keeps the census clean.

Proposed worker_ops skill wording (Ravi lands with judgment):
"An audit is admitted only with a named film use: a video research
AUDIT job entering running/code-done carries film_use {consumer:
existing build/gen job id, element: film element or decision it
changes} or jobsdb refuses by name; scheduled registration stays
open, history untouched (SYS-AUDIT-ADMISSION-FILM-USE)."
