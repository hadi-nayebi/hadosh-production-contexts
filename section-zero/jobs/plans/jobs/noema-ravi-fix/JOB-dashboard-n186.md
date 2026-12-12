---
id: N-186
row: N-186
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: 2026-12-11 16:49 EST
attempts: 1
report: JOB-dashboard-n186.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 0, minutes: 1}
start: 16:49
end: 16:49
branch: muse/sz-jobs
base: cc698c6
json_writes: 0
plan_ready: no
---

# N-186 fix dashboard_stats owner/status running
PENDING/OBSERVE: N-180 defects — script reads legacy agent/job/pass, r-022 schema is owner/id/family + nested review{}; running_now=0 despite dispatch because status never running at creation.
PLAN: alias id->job, owner->agent, family->pass; parse nested + inline review (reviewer/effective/sourced_items/minutes/ok->verified_ok/wrong->verified_wrong); count status running|claimed as running_now and list ids; this doc created status:running to prove count, closed after verify.
EXECUTE: dashboard_stats.py aliases id/owner/family, nested+inline review parsing, owner column, running|claimed count with ids.
VERIFY (this doc status:running at run): jobs=104 by_owner {'noema': 104} (was agent '?'=99) by_effective pending-review=70 '?'=2 (was 55/18) running_now=1 running=['N-186'] max_concurrent=35 (coarse HH:MM overlap, inflated — not live concurrency).
CONDENSE: create job doc status:running at dispatch, close done-unreviewed; dashboard counts owner/status truthfully. Ravi review owed, never self-review.

STATS: `N-186,ALL,DOC,16:49,16:49,1,104,104,0,0,0,2,pending-review,ravi,0,0,0,no,y`
