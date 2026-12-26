# REV-WIP-STAGES-LIVE-6 — review of WIP-STAGES-LIVE-6 (commit 0478998)

Run 2026-12-25 ~04:18–04:20 EST. CPU rule kept: no Blender/ffmpeg/full CI;
each test alone under `flock render-slot/cpu.lock nice -n 15`.

## Verdicts (per-job `review_verdicts`)

- **WIP-STAGES-LIVE-6 = right way** (now done).
- WIP-STAGES-LIVE-5 / -4 / -3 / -2 / WIP-STAGES-LIVE = shortcut (superseded
  by LIVE-6; their defects were closed across the redo chain).

## What was checked

The LIVE-5 defect: throughput.py's cut_system order was classed
launch-nothing, but `judge()` emits it from past windows with no count of
currently running system jobs, so at exactly 3 awaiting review with 0 system
jobs running its done-when ("1 system job runs") was satisfiable only by
launching a system build into the full review column.

Fix in 0478998: done-when reworded to "at most 1 system job runs" in
throughput.py, the word-for-word copy in roles/process-reviewer.md (which
also says "Register no new system jobs this run"), and ORDER_GATE_TABLE.
Plus a whole-class exact-running-state table over all 45
launch-nothing/no-launch templates: any new exact-state done-when in either
class fails the test until probed.

## Evidence (mine, not the builder's)

- Probe `scratch/rev-wip-stages-live-6/probe.py`: 83 templates
  (18 gated, 5 review-launch, 8 launch-nothing, 3 slot-admission,
  12 register-only, 37 no-launch); 45 launch-nothing/no-launch, 8 exact-state
  listed. A broader audit than the builder's regex (running/runs/worker/at
  least/exactly/minimum/numbers/one/two/three over done-whens AND order
  bodies) found no unlisted exact-running-state done-when: the unlisted
  matches are numeric thresholds (24 h, 60 min, 1080 px, 90%, 25%) and Ravi
  actions needing no worker. All-classes runs/running done-whens sit in
  gated / review-launch / slot-admission, except the 8 listed.
- Probe `scratch/rev-wip-stages-live-6/probe2.py`: throughput judge at
  awaiting_review=3 emits cut_system with "Done when at most 1 system job
  runs" (0 running satisfies it). Drift r_mix cut twin at awaiting 3 and 4:
  no cut order at 0/1 system running, order at 2, and no launch orders in
  any case — the exact-count wording there is genuinely guarded to >1
  running (`if len(sysj) > 1`, drift_check.py:541), per the skill's
  unless-guarded clause.
- Source guards read directly: one-render order only at `renders >= 2`
  (dashboard.py:460); merge order only for pairs of running same-unit build
  blocks (dashboard.py:452-458). Stopping/merging satisfies both; neither
  can fire at zero running.
- Grep for other copies of "1 system job runs": only the guarded drift twin
  live; remaining hits are old scratch copies under roles/rfix-*/old and the
  REV-WIP-STAGES-LIVE-5 report (historical).
- Builder suite re-run under cpu.lock: roles/test_roles_fix.py **90/90**,
  including known-bad 15b3715 demanding exactly 1 running.

## Why right way

Matches what Hadi was told ("when 3 are waiting, I review before starting
any new build") and independent Kanban practice: a column at its WIP limit
is full — nobody starts new work, the team helps finish/review what's there
(stop starting, start finishing); new work starts only when capacity frees
up. Sources: tidoflow.com/blog/wip-limits-kanban ("If Review is full,
developers should review rather than start new work"),
tutorialscenter.com/jira-agile/kanban ("When a column is full, nobody
starts new work in it"), spark-academy.nl/en/kennisbank/kanban ("only start
something new when capacity frees up"). The cut/stop done-when now reads
"at most N runs" for the unguarded emitter and keeps exact wording only
where emission is guarded to >N running — exactly the worker_ops right way
written at REV-WIP-STAGES-LIVE-5 — and the whole class is pinned by a test
that fails on any new unprobed exact-state done-when, so the classification
cannot silently rot.

Flags, no verdict change: throughput order body still says "cut system jobs
to the one aimed at the measured bottleneck" — the at-most done-when plus
"stop or hold the others" and the process-reviewer's "register no new
system jobs" make the zero-running reading unambiguous. Post-render green
kit/ci.py still owed before the Unit 2 dump (not this job's scope).
