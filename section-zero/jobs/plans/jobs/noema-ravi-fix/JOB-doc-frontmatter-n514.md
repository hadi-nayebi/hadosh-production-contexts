---
id: N-514
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:50 EST"
branch: muse/sz-jobs
---

# N-514 DOC audit — frontmatter completeness, ravi-fix JOB*.md vs r-022 schema (read-only grep, no code run)

Scope: all 411 `JOB*.md` in ravi-fix; schema = 13 top-level fields id, beat, kind, status, owner, reviewer, effective, plan_ready, json_writes, gaps_closed, duplicates, updated, branch. Nested `review:` subfields do not count as top-level. Never self-reviewed; reviewer ravi, pending-review.

## Claims (max 3)

1. **Only 11/411 (2.7%) fully schema-complete.** All 411 have a frontmatter block; the 11 complete files are the recent W set JOB-ctx-w-b005-n489, b006-n490, b009-n498, b010-n499, b011-n500, b012-n501, b013-n502, b014-n503, b016-n504, b017-n505, b018-n506. Dashboard scripts keying on full schema silently drop/misread the other 400.
2. **Missingness is concentrated in effectiveness fields:** duplicates 394/411 missing, gaps_closed 394, kind 375, reviewer 372, effective 372 (older files nest reviewer/effective under `review:`), json_writes 322, plan_ready 251. So effectiveness/plan_ready stats computed from frontmatter alone undercount by construction — absence ≠ 0/no unless backfilled or parser reads nested/legacy forms.
3. **Identity fields are nearly complete:** status 0 missing, id 3, beat 4, owner 11, branch 11, updated 15. Fix is therefore mechanical backfill/defaults for the 7 effectiveness fields (kind/reviewer/effective/plan_ready/json_writes/gaps_closed/duplicates) on legacy files, not re-creating jobs; no new observe spawns needed for this.

gaps_closed: 0. duplicates: 0. plan_ready: no.

STATS: `N-514,ALL,DOC,17:49,17:50,1,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,ravi-fix JOB*.md frontmatter grep`
