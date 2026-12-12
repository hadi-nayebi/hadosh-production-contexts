---
id: N-180
row: N-180
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: 2026-12-11 16:49 EST
attempts: 1
report: JOB-dashboard-n180.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 95, minutes: 1}
start: 16:49
end: 16:49
branch: muse/sz-jobs
---

# N-180 dashboard script counts 16:49 EST

Ran `dashboard_stats.py` (frontmatter only):

```
jobs=95
by_status {'done': 29, 'pending': 2, 'done-partial-unreviewed': 7, 'done-unreviewed': 52, 'done-partial': 3, '?': 2}
by_agent {'?': 92, 'noema': 3}
by_effective {'yes': 10, 'no': 18, 'pending-review': 51, '?': 16}
running_now=0 max_concurrent=35
```

Defects: agent field renamed owner in r-022 schema, script still reads agent → 92 unknown. running_now=0 despite 9-wide dispatch (status not set running at creation). max_concurrent=35 inflated by overlapping coarse times.

STATS: `N-180,ALL,DOC,16:49,16:49,1,95,95,0,0,0,3,pending-review,ravi,0,0,0,no,y`
