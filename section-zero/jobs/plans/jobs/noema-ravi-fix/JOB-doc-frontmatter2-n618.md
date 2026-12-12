---
id: N-618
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
updated: "2026-12-11 18:10 EST"
branch: muse/sz-jobs
---

# N-618 DOC audit — frontmatter completeness recount update (read-only grep, no project code run)

Scope: snapshot of all 519 `JOB*.md` in ravi-fix before this file was written (this file makes 520); schema = 13 top-level fields id, beat, kind, status, owner, reviewer, effective, plan_ready, json_writes, gaps_closed, duplicates, updated, branch. Nested `review:` subfields do not count. Compared against N-514 (411 files). Never self-reviewed; reviewer ravi, pending-review.

## Claims (max 3)

1. **119/519 (22.9%) fully schema-complete, up from 11/411 (2.7%) at N-514.** All 519 have frontmatter/status. Complete set = 104 `JOB-ctx-w-*` + 15 `JOB-doc-*`. The +108 files since N-514 are exactly the +108 complete files: new-file compliance is now working.
2. **Legacy deficit is frozen — zero backfill since N-514.** Missing counts are byte-identical to N-514: duplicates 394, gaps_closed 394, kind 375, reviewer 372, effective 372, json_writes 322, plan_ready 251. Improvement is accretion of compliant new jobs, not repair; a full-schema dashboard still drops/misreads 400/519 (77.1%), and absence of effectiveness fields still must not be read as 0/no.
3. **Identity fields remain near-complete:** status 0 missing, id 3, beat 4, owner 11, branch 11, updated 15. Fix remains mechanical backfill/defaults for the 7 effectiveness fields (kind/reviewer/effective/plan_ready/json_writes/gaps_closed/duplicates) on the 400 legacy files, not new observe spawns.

gaps_closed: 0. duplicates: 0. plan_ready: no.

STATS: `N-618,ALL,DOC,18:08,18:10,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
