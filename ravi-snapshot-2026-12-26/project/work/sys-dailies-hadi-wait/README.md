# SYS-DAILIES-HADI-WAIT

DAILIES fired its binding "send Hadi a preview" order while every
changed stretch was already delivered and Unit 3 waited only on
Hadi's watch (joined Units 1-3 draft sent 07:33 EST Dec 26; auditor
08:36, 63 min, repeating since). Its only cure was resending
unchanged film. Now the rule reads the structured waiting-on-Hadi
evidence and reports a note instead. No film resent.

## Fix

- `focus.hadi_wait_state(reg, now)` (ops/focus.py): evidence only
  when a held job carries a well-formed structured `waiting_on`
  blocker (`focus.waiting_on_hadi`, the STALEHOLD predicate), every
  dependency of that job is done, every delivered id is a done
  `preview_delivery` job (a real delivery, never an unrelated
  finished job), and nothing undelivered is in flight: no live
  preview/daily job and no open constraint-seed job (draft render,
  RENDER*, DAILY-/DRAFT-, preview delivery; `focus._is_constraint_seed`).
- `focus.preview_state`: no live preview job + that evidence returns
  state `waiting_hadi`, evidence naming the held job, since and
  delivered ids, order "No action required: waiting on Hadi's watch
  ... resending unchanged film would be a fake preview. DAILIES
  orders again when a new preview/daily or render job opens."
  One source for drift and the constraint panel, as before.
- `drift_check.r_dailies` and `constraint_panel.diag`: `waiting_hadi`
  joins the note/sev1 states beside unmet/running/waiting_deps.

Anything else keeps the binding order: a ready undelivered daily, an
open draft/render job, prose or malformed `waiting_on`, empty/future/
fake delivered, an unfinished or missing lock dependency, or a
waiting job that is not held.

## Proof (known-bad first)

- probe-before.log: 10 passed, 2 failed -- the reference live shape
  (delivered, held only on Hadi) earned the drift resend order;
  every undelivered/malformed shape already fired.
- probe.log: 12 passed, 0 failed. probe-rerun.log diff-empty.
- test.log: `test_auditor_dailies_rule.py` 73/73 PASS (15 new
  waiting_hadi cells: reference note + panel sev1, ready daily, open
  DRAFT/RENDER/DAILY seeds, 9 malformed/fake shapes). First run
  crashed on an unhashable job id in the new byid build; fixed to
  string ids only, fail-closed.
- test-drift.log: 22 rules, 44 cases, ALL PASS.
- test-trigger.log: `test_dailies_trigger.py` 350/350 ALL PASS.
- test-roles-fix.log: 110/111 PASS; the one failure is the sibling
  unclassified voice-outages order template (stale list empty; this
  job adds no DO NOW template, its order is "No action required"),
  named in the SYS-STALEHOLD-HADI-WAIT and
  SYS-REDO-THIRD-PATCH-REFUSE reports, not this job's.
- census.log (live register): source jobs 1434, judged 1, named
  unjudged 1433; waiting_on carriers 1, well-formed LOCK-U3; live
  preview jobs 0; open constraint seeds 0; preview_state
  waiting_hadi; live DAILIES findings 1, severity note, last
  watchable 242 min ago, order "No action required".

## Diff

Against pre/ copies: focus.py 61 changed lines (hadi_wait_state +
preview_state branch), drift_check.py 8, constraint_panel.py 11,
test_auditor_dailies_rule.py 87. Lesson folded into worker_ops.

## Named limits

- A held draft/render job (parked, not open) does not block the
  note; when it releases it becomes an open seed and DAILIES orders
  again. A changed stretch with no job registered at all is
  invisible to every register rule, as before.
- `since` is not bound to the delivered jobs' finish times (same
  limit as the STALEHOLD predicate); the delivered ids themselves
  must be done delivery jobs, which is the evidence that counts.
- The age still shows as a note every dashboard (information, per
  the visible-reports rule); it stops ordering, it does not vanish.
