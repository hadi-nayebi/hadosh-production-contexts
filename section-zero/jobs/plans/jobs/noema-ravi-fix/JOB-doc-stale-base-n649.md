---
id: N-649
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
updated: "2026-12-11 18:15 EST"
branch: muse/sz-jobs
---
# N-649 DOC audit stale-base/package defects census (read-only grep of JOB*.md in ravi-fix/, no project code run)

Method: 547 `JOB*.md` files grepped case-insensitively for stale/base/package/rebase/rejected terms; counts below are lines/files unless stated. Census only — no file edited except this job doc, no live re-fetch, so staleness itself is not re-verified here.

## CLAIMS (3, 0 duplicates)
1. **Stale-base defect is badly under-labelled, so keyword triage misses it:** 100/547 files contain `stale` (127 lines; ctx 54, doc 24, review 12, other 10), but explicit `stale-base` appears in only 2 files (JOB-ctx-w-b005.md, JOB-ctx-w-b006.md, both "local copy, stale-base risk vs live cc698c6") and `stale package` / `stale-package` / `packaged against` / `stale base` in 0. The same risk hides under synonyms: `stale-risk` 6 files, `may be stale` 4, `local copy` 22 lines/16 files, `re-fetch` 17 files, `not re-fetched` 3, `stale vs` 24 files. A dashboard/grep keyed on "stale-base" therefore finds 2% of stale-flagged docs.
2. **Base pinning is too weak to judge or expire a package:** `live_base` in only 4 files, `head_sha` 1, `base_sha` 0, loose `base:` 49; of the 100 stale-flagged files, only 17 pin `cc698c6`/`live_base`/`head_sha` and 83 pin none of them. Meanwhile multiple live bases co-exist in the corpus — `cc698c6` 90 lines/65 files, `3f47149` 30/17 (only 1 file cites both), `6e5eb84` 3/3, `26a4efe` 2/1 — so most stale warnings name neither the base diverged from nor an expiry, matching JOB-review-direction-n160.md's "Stale vs live, no live_base/expiry."
3. **Package consequences are recorded scattered, with no stale-base register:** `rebase` 29 lines/19 files, `rebased` 4/4, `rejected` 17/16, `never integrate(d)` 10/10 (mostly staged builds vs voice-only repo shells), `superseded` 33/30. Concrete package failures exist in prose only — e.g. JOB-r013-fix689.md: RAVI-ZERO packages rejected, FIX-6/9/8 package based on 3f47149 not r-013 live 26a4efe, rebase diff still owed; JOB-dashboard-stats.md: RAVI-ZERO v1-v5 rejected. Fix for Ravi to rule: require `live_base:` + `stale_risk:` frontmatter on every package/job doc and a register row when a package is rejected/rebased; until then no stale-base count from these docs is trustworthy. Reviewer ravi pending-review; never self-review; plan_ready no.

STATS: `N-649,ALL,DOC,18:13,18:15,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
