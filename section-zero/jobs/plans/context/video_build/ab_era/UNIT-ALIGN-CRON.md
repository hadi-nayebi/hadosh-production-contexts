# UNIT-ALIGN wakeup — cron body (C453 + C483, ask A-649)

House pattern: goal crons live as front-matter files under
`~/workspace/goals/section-zero-polish-through-language-space/crons/<cadence>/`
and are created with the cron tools by Ravi-main (a worker cannot create a
schedule). Draft copy: `crons/hourly/sz-unit-align__interval@6h.md`
(enabled: false until Ravi-main creates it). Exact body:

---
id: sz-unit-align
title: Section Zero per-unit alignment + A/B era wakeup
enabled: true
owner: goal:section-zero-polish-through-language-space
mode: task
schedule: {kind: interval, timezone: America/New_York, every: 6h}
timeout_secs: 1800
delivery: [{chat_id: 60223047-5f91-44d4-9067-3f85920d3279}]
---
UNIT-ALIGN (Hadi 2026-12-17 23:53 per-unit alignment wakeup; Hadi
2026-12-19 21:11 U1/U2 score 95, NOT locked, A/B era). P=~/workspace/
section-zero/polish/plans. Records: P/context/video_build/ab_era/U<n>.json;
gate: python3 P/core/jobs/unit_align_check.py check (must pass; a refusal
is fixed this run, never reported twice). Each run, per 95+ unit: fresh
git on muse/sz-jobs + muse/sz-next + muse/section-zero-polish; compare
live/JSON/assets against the approved PDF + locked transcript; append any
drift to the record's alignment.drift with branch:path evidence and set
alignment.last_checked. One A/B worker per unit, ONE open A/B at a time:
if no variant is open and a proposed problem exists, launch one worker to
build that single variant (equal-or-better in every aspect, with/without
artifacts + scorecard recorded in the unit record); workers only propose,
never change main. Objective problems are fixed with an objective-fix
record in main_changes; taste variants land only with Hadi's choice
recorded. A unit Hadi newly scores 95+ gets a seed record this run.
Report [WAKEUP · UNIT-ALIGN · <TIER>]: per unit score, drift count, open
variant or next problem, gate result. Voice note attached. Land record
updates via jobcommit queue; verify in fresh git.
