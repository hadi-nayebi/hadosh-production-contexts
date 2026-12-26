# REV-WIP-STAGES-LIVE — review of WIP-STAGES-LIVE (commit 92637c9)

Reviewer, Dec 25, 2026 ~03:57–04:05 EST. No Blender, ffmpeg, full CI or
dashboard image render; every test alone under
`flock render-slot/cpu.lock nice -n 15`.

## Verdict

| Job | Verdict | Status |
|---|---|---|
| WIP-STAGES-LIVE | **shortcut** | stays code-done; redo WIP-STAGES-LIVE-2 + re-review REV-WIP-STAGES-LIVE-2 registered |

The structure is right (one source in focus.py, gate in launch_plan, strip
line, both flag states tested, role text). Two defects sit inside the job's
own scope: the gate fires one job too late, and one launch path is ungated.

## What is right (measured)

- `focus.launch_plan(..., n_awaiting_review)`: with the flag on and the gate
  tripped only review jobs pass; in-progress room uses `IN_PROGRESS_CAP` 6.
- Strip line prints from `focus.wip_stages` (live now:
  "In progress 3/6 · Review 4/3 · Blender-waiting 1 · Ready 2"); over-cap
  diag orders match `drift_check.r_wip`; flag off restores the single cap.
- `test_roles_fix.py` 59/59, `test_constraint.py` 22/22, `test_drift.py`
  all pass — re-run, each alone.

## Defect 1 — the review gate opens at 4, not at 3

Probe `scratch/rev-dash-problem-stale-2/probe_wip.py` (live flag True,
ready = build B1 + REV-X):

    awaiting review 2 -> launch ['B1', 'REV-X']
    awaiting review 3 -> launch ['B1', 'REV-X']   <- build launched with the column full
    awaiting review 4 -> launch ['REV-X']

The test pins this (`"3 awaiting review (at cap) -> builds allowed"`).

- **Kanban pull rule:** a column at its WIP limit is full; nothing new is
  pulled toward it, and upstream people review instead of starting new work
  ("If Review is full, developers should review rather than start new
  work", https://tidoflow.com/blog/wip-limits-kanban; "When a column hits
  its WIP limit: STOP pulling new work into that column. Look downstream",
  https://skilldb.dev/skills/project-management-skills/kanban; "When a
  column is at its WIP limit, no new work enters",
  https://www.pmp2pass.com/PMP_Agile_Kanban_Left.html; limit the full column
  "and the one before it, so upstream work pauses",
  https://agilepantry.com/library/wip-limits, citing Anderson, *Kanban*,
  2010). A build launched at review 3/3 finishes into a full column, so the
  limit of 3 is breached by design.
- **What Hadi was told** (Ravi, 03:53 EST, text and voice): "When 3 are
  waiting, I review before starting any new build." The code does that only
  at 4.

Right way: block new builds when awaiting review **>= REVIEW_CAP** (column
full); the over-cap warning/order stays at **> REVIEW_CAP**. Reviews always
allowed.

## Defect 2 — the plan-block launch path is not gated (builder's flag, judged)

`dashboard.py` ~line 475, `diagnose()`: `_focus.launch_plan(ready,
len(workers_running), _run_blocks)` — no `n_awaiting_review`. It emits
binding "DO NOW: Ravi launch <block>" orders for ready plan.json blocks. The
job's own lesson says the cap is "enforced where launches are decided"; this
is a second place launches are decided, so with review 4/3 live it can
still order a build block. One rule must hold on every path that issues a
launch order (same class as CI discovery scanning a convenient slice).
Right way: pass the same `n_awaiting_review` there (blocks typed review /
id REV- pass, others held), plus a test that a ready build block gets no
launch order at review >= 3.

## Flags (no verdict change; outside this job's scope, pre-existing definitions)

- `focus.rank` returns None for `REV-WIP-STAGES-LIVE` (unit null, id not
  DASH/KIT/GATE, type review), so this running review is missing from
  "In progress" — the strip under-counts running system reviews whose id
  doesn't carry a neutral prefix. Neutral-positive rule from DASH-READY-FOCUS2
  should recognise `kind: system` + `unit: null` ops/review jobs.
- `DASH-PROBLEM-STALE` (shortcut, redo code-done) counts in "Review" though
  it awaits supersession, not review. Closes when this review run supersedes
  it (done in this run).
