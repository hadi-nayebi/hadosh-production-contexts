# REV-WIP-STAGES-LIVE-5 — Dec 25, 2026 ~04:15–04:17 EST

Verdict: **WIP-STAGES-LIVE-5 = shortcut** (narrow, stays code-done);
WIP-STAGES-LIVE-4/-3/-2 and WIP-STAGES-LIVE stay shortcut. Per-job
`review_verdicts` recorded. Redo `WIP-STAGES-LIVE-6` and
`REV-WIP-STAGES-LIVE-6` registered.

## Right and measured

- Critpath rule 6 is genuinely gated through `_may_start`: builder suite
  re-run under `cpu.lock` (nice 15) **83/83**, including rule 6 note-only
  at exactly 3 awaiting review with a build path block, order standing at
  2, order standing at 3 with a review path block, and known-bad
  `1ea34ba` ordering "a path block runs" at exactly 3.
- The mechanical enumeration is real: AST extraction over ops/*.py +
  roles/*.py (tests/backups excluded; the excluded
  `backup_constraint_panel...py` is imported nowhere) yields exactly the
  83 templates in `ORDER_GATE_TABLE`, and a synthetic new template is
  caught. The finite docstring claim in `focus.gated_ready` now matches
  that construction.
- Recurring-finding wrapper (classed gated): measured with
  `scratch/rev-wip-stages-live-5/probe.py` — `drift_check.track` embeds
  only the instance order that already fired (post-gate), so no build is
  named beyond what the gated emission named. Conservative and correct.
- The 37 no-launch templates name Ravi actions with no worker and no
  worker-running done-when (send Hadi a preview, fix a panel and rerun
  the dashboard, register edits, merge already-running renders); none
  requires starting a build job. Review-launch, register-only and
  slot-admission (already-pulled Blender work, excluded by design in
  the docstring) classifications hold.
- Independent Kanban sources confirm a column at its limit is full:
  stop starting, swarm/review instead (tidoflow.com/blog/wip-limits-kanban;
  tutorialscenter.com/jira-agile/kanban). Matches what Hadi was told:
  "when 3 are waiting, I review before starting any new build."

## Why shortcut

One launch-nothing classification is wrong. `throughput.py` `judge()`
emits the cut_system order — "DO NOW: Ravi cut system jobs to the one
aimed at the measured bottleneck ({}); stop or hold the others...
Done when 1 system job runs and the next window's video_per_h or lead
time is >10% better." — from past windows only, with no count of
currently running system jobs. Measured (probe above): with
`awaiting_review=3` and two flat windows it fires verbatim. The order
is live: the coordinator runs throughput.py every dashboard and the
process reviewer repeats it word for word (roles/process-reviewer.md).
At exactly 3 awaiting review with **0 system jobs currently running**
(system work in past windows, none now), its done-when is satisfiable
only by launching a system build into the full review column. The
drift_check twin template is guarded to >1 system jobs running and is
genuinely launch-nothing; the throughput one is not, so the table's
launch-nothing class overclaims for it.

## Right way (written into worker_ops)

A cut/stop order's done-when reads "at most N runs", never "N runs",
unless emission is guarded to more than N currently running. Redo:
reword the throughput cut order's done-when to "at most 1 system job
runs" (or guard emission on >1 currently running), update the
word-for-word copy in roles/process-reviewer.md in the same edit,
keep the table classification truthful, and probe at exactly 3
awaiting review with 0/1/2 system jobs running. Probe every
launch-nothing/no-launch template at the boundary with the running
count at zero, not only in the state its verb presupposes.
