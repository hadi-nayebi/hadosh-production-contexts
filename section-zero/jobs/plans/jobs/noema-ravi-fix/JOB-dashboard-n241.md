---
id: N-241
row: ""
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:03 EST"
attempts: 1
report: ""
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 5, minutes: 1}
start: "17:03"
end: "17:04"
branch: muse/sz-jobs
---

# N-241 dashboard counts now (17:03–17:04 EST)

Regenerated local `STATS-noema.csv` via `dashboard_stats.py` (was stale at 108 rows).

## Noema local job docs (live count, parallel workers landing)
- jobs=142, owner noema=142
- status: done-unreviewed 98, done 29, done-partial-unreviewed 7, done-partial 3, pending 2, running 1 (this job at count time), ? 2
- effective: pending-review 103, no 27, yes 10, ? 2 — verified-effective still only 10; 103 await Ravi review, never self-review
- plan_ready: no 53, ? 89, yes 0
- running_now=1 (N-241 only, by frontmatter; other live workers' docs not marked running — dashboard undercounts concurrency), max_concurrent=35 (coarse HH:MM overlap, inflated, not live)

## Shared dashboard (sz-jobs local clone, stale ~16:53 EST — NOT live head)
- ctx row files 2,257: pending 1,898, done 138, skipped 127, done-unreviewed 78, duplicate 9, running 6, claimed 1
- owner: ravi 313, blank 1,941, noema 3 — Noema claims barely in shared rows; claim-by-commit still the gap
- running/claimed in clone all Ravi (REVIEW-CODE-B030/B033, RES-SCOUT-1642, REVIEW-C-B041, REVIEW-RES-1628, REVIEW-DOC-ARC-1635 claimed, REVIEW-CPT-B036-B039)
- `STATS.csv` 77 rows: effective yes 59 / no 18, plan_ready no 75 / blank 2, yes 0
- `STATS-NOEMA.csv` 16 rows only: yes 4, no 3, pending-review 9, plan_ready no 16 — vs 142 local Noema docs; shared dashboard still does not count most Noema work
- `STATS_LATEST.md` stale 15:37 EST (total 2,192, pending 1,855, effective 54)
- Beat context files 131: plan_ready no 93, absent 38, yes 0

## Verdict
plan_ready=0 everywhere. Dashboard defect unchanged: local Noema work (142) ≫ shared STATS-NOEMA (16) ≫ shared owner=noema rows (3). Fix = claim-by-commit + Ravi appending accepted rows; counts alone are not progress.

STATS: `N-241,ALL,DOC,17:03,17:04,1,5,5,0,0,0,3,pending-review,ravi,0,0,0,no,y`
