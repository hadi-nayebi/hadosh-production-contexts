---
type_id: UNIT-ALIGN
group: ab
subgroup: alignment
version: 1
status: draft-for-review
kind: atomic
children: []
owner: main
default_lane: reviewer
ready_when: "a unit record exists in plans/context/video_build/ab_era/ (Hadi score >=95) and its alignment.last_checked is stale or a variant/problem changed"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same unit"
do_not_pick_when: "another UNIT-ALIGN or A/B variant is open on the same unit (one A/B at a time, Hadi 2026-12-19 21:11)"
filter_tags: [ab, alignment, unit]
side_chats: ["reviewer"]
inputs: ["plans/context/video_build/ab_era/U<n>.json", "approved unit PDF", "locked transcript", "live page (muse/section-zero-polish)"]
output: "unit record refreshed: alignment vs PDF+transcript+live with drift evidence; at most one open A/B variant with with/without artifacts and no-aspect-worse scorecard; main changes only as objective-fix records or Hadi choices"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "rerun the gate; sample drift claims against fresh git on sz-jobs/sz-next/polish"
film_or_system: system
skills_to_load: []
standards_groups: []
info_flow: "A/B"
compartment: unit
deliverables:
  - {kind: file, path: "plans/context/video_build/ab_era/<unit>.json", check: "python3 plans/core/jobs/unit_align_check.py check"}
hadi_verdict: false
---
# UNIT-ALIGN — per-unit alignment wakeup; video changes only via A/B

Hadi 2026-12-17 23:53: every 100% unit gets a recurring wakeup comparing
video/JSON/assets/live against its approved PDF and transcript, flagging
drift; fixes reach the video only as A/B variants vs main. Hadi
2026-12-19 21:11: U1/U2 score 95, NOT locked — A/B era: one A/B worker
per unit, one A/B at a time to completion, workers only propose problems
and never change main; objective problems fixed with a record, taste
questions become variants shown with/without, equal-or-better in every
aspect, rejection starts another. Concepts C453 + C483; ask A-649.

Records: plans/context/video_build/ab_era/U<n>.json. Gate:
core/jobs/unit_align_check.py (refuses a second open variant, a
worse-aspect variant, a shown variant without with/without artifacts or
scorecard, a taste landing without Hadi's choice, and any silent main
change). Wakeup cron body: context/video_build/ab_era/UNIT-ALIGN-CRON.md.
