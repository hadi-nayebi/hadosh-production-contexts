# REV-WIP-STAGES-LIVE-4 — 2026-12-25 ~04:11–04:13 EST

Verdict: **WIP-STAGES-LIVE-4 = shortcut** (narrow, stays code-done);
WIP-STAGES-LIVE-3/-2 and WIP-STAGES-LIVE stay shortcut. Per-job
`review_verdicts` recorded; register check OK (477 jobs).

## Right and measured

Both new gates work at the boundary (my probe
`scratch/rev-wip-stages-live-4/probe.py`, under cpu.lock):

- Question block: 2 awaiting review → "give it a research worker. Done
  when that worker is running" stands; 3 and 4 → "register and schedule
  a research job… Done when that research job is scheduled".
- Clear-the-blocker: 2 → original order stands; 3 and 4 → "record its
  owner… Done when the owner is named or a review worker is running".
- Builder suite re-run alone under cpu.lock: `roles/test_roles_fix.py`
  77/77 PASS, incl. known-bad 6b2d94f ordering a research worker at 3.
- Finite docstring list in `focus.gated_ready` names both paths.

Independent research: a Kanban column at its WIP limit is full — nobody
starts new work, the team helps finish/review what's there ("stop
starting, start finishing"; if Review is full, developers review rather
than start new work). Sources: tidoflow.com/blog/wip-limits-kanban,
tutorialscenter.com/jira-agile/kanban. This matches what Hadi was told:
"when 3 are waiting, I review before starting any new build."

## Why shortcut

I enumerated live `DO NOW` orders by order text and done-when phrasings
across ops code (dashboard, drift_check, critpath, constraint_panel,
method_panel, skills_panel, throughput, roles/) and found one launch
path neither gated nor excluded in the finite list: **critpath rule 6**
(side work), `critpath.py:368`:

> DO NOW: Ravi give the slot to the critical path before any side job.
> Done when a path block runs.

Measured in a scratch copy (ready build path block, exactly 3 code-done
awaiting review, side work off path): rule 1 correctly notes "Review
column full (3/3 awaiting review): reviews launch before any new build,
no start order", while rule 6 in the same output orders "Done when a
path block runs" — satisfiable only by starting the build block into a
full review column. Rules 1/2/3 were gated in LIVE-3; rule 6 was missed
because its done-when is a state, with no launch/start verb.

## Right way (written into worker_ops)

Enumerate every rule of a multi-rule module and orders whose done-when
is a state ("a path block runs"). Gate critpath rule 6 through the same
`_may_start`/`review_gate_binds` check: order it only when a startable
(review) path block exists, else a reviews-first note; name rule 6 in
`gated_ready`'s finite list. Redo `WIP-STAGES-LIVE-5` (est 6, scheduled
behind this review) and `REV-WIP-STAGES-LIVE-5` registered.
