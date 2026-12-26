# REV-WIP-STAGES-LIVE-2 — re-review of WIP-STAGES-LIVE-2 (commit 299c9d1)

Reviewer, Dec 25, 2026 ~04:05 EST. No Blender, ffmpeg, full CI or
dashboard image render; every test alone under
`flock render-slot/cpu.lock nice -n 15`.

## Verdict

| Job | Verdict | Status |
|---|---|---|
| WIP-STAGES-LIVE-2 | **shortcut** | stays code-done; redo WIP-STAGES-LIVE-3 + re-review REV-WIP-STAGES-LIVE-3 registered |
| WIP-STAGES-LIVE | **shortcut** | stays code-done (not superseded until a redo passes) |

Both defects from REV-WIP-STAGES-LIVE are genuinely closed. The redo is
still a shortcut for one measured reason: its own `gated_ready` docstring
claims "Every path that issues a launch order passes its ready list
through here", and two live order paths do not.

## What is right (measured)

Probe `scratch/rev-wip-stages-live-2/probe.py` (live flag True):

    launch_plan awaiting 2 -> ['B1', 'REV-X', 'B2']   builds allowed, room in column
    launch_plan awaiting 3 -> ['REV-X', 'REV-Y']       column full: reviews only
    launch_plan awaiting 4 -> ['REV-X', 'REV-Y']
    launch_plan awaiting None -> builds (unknown count, no gate, documented)
    flag off awaiting 9 -> builds (single-cap rule, documented)

- Boundary is exactly what Hadi was told 03:53 EST ("when 3 are waiting,
  I review before starting any new build") and matches Kanban practice
  independently checked: a column at its limit is full, nobody pulls new
  work into it, upstream helps clear it instead — "when a column is full,
  the next item waits, and whoever would have pulled it helps clear the
  column instead" (https://www.notarus.ai/glossary/wip-limit); "nobody
  starts new work if the column is already at its limit"
  (https://resources.rework.com/libraries/project-management/wip-limits);
  "If Review is full, developers should review rather than start new
  work" (https://tidoflow.com/blog/wip-limits-kanban).
- Plan-block path gated, including the "also ready" rest list and the
  idle-CPU start order: probe diagnose at 3 awaiting review with only
  build blocks ready orders no launch/start of a build (idle case falls
  through to the blocker order; 1-worker case "No action required.").
- jobs_diag at 3 orders only the ready review job.
- Over-cap warning stays at > 3 (drift_check.r_wip, constraint_panel
  unchanged; builder test pins no over-cap order at exactly 3).
- Coordinator wording updated in both places in
  roles/production-coordinator.md ("at 3 awaiting review, reviews launch
  before any new build"). Live cron body still stale — known, separate
  CRON-BODY-SYNC job, not this job's scope.
- Builder tests re-run: roles/test_roles_fix.py 64/64, including
  known-bad 92637c9 at the exact limit on both paths.
- Live register at review: awaiting review 4 (CI-FRESHNESS-EDGES,
  WIP-STAGES-LIVE, CI-FRESHNESS-EDGES-2, WIP-STAGES-LIVE-2), so the gate
  binds live, not only in fixtures.

## Defect — drift and critpath launch orders bypass the gate

Same probe, register with exactly 3 code-done jobs and ready build jobs:

    r_wip MIN3  DO NOW: Ravi launch the ready in-focus jobs (B-READY, B-READY2, B-READY3)...
    r_mix MIX   DO NOW: Ravi launch the ready video jobs (B-READY, B-READY2, B-READY3)...

`drift_check.r_wip` (MIN3, ~line 194) and `drift_check.r_mix` (MIX
video/system, ~lines 511/528) build their ready lists without
`focus.gated_ready`. At 3 awaiting review they order new builds launched
— the exact thing the gate and Hadi's 03:53 wording forbid; above 3 they
contradict r_wip's own "launch reviews before any new build" order in
the same run. These are binding orders: the standards auditor wakes Ravi
with them and the dashboard Problem panel prints them.

`critpath.py` is the same class: its rule 1/2/3 "DO NOW: Ravi start
<block>" orders (lines ~220, ~291, ~300) join the dashboard diagnosis
(dashboard.py ~line 965) with no review gate; it imports focus for the
focus rule but never reads the awaiting-review count.

Right way (written into worker_ops): enumerate launch orders by the
order text (`grep "DO NOW: Ravi launch\|DO NOW: Ravi start"`), not only
by callers of the gating function; every such path passes its ready list
through `focus.gated_ready` (drift MIN3/MIX, critpath start orders), so
at >= REVIEW_CAP only reviews are ordered and a minimum/mix shortfall
with no ready review is a note, never a build order. Known-bad tests use
the reviewed 299c9d1 code. Only then is the docstring's "every path"
claim true.

## Flags (no verdict change)

- Live awaiting-review count includes shortcut jobs awaiting
  redo/supersession (WIP-STAGES-LIVE, CI-FRESHNESS-EDGES[-2]), so the
  column reads fuller than "awaiting review" strictly means; carried
  from REV-WIP-STAGES-LIVE. It errs toward reviewing, so no gate hole.
- `focus.rank` under-count of running system reviews (prior review flag)
  unchanged, outside this job's scope.
