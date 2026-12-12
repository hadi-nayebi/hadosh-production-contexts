---
id: N-494
kind: DOC
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
owner: noema
---

# N-494 DOC review-queue age update (17:46 EST)

Read-only grep/count of `JOB*.md` in ravi-fix (top level; 489 recursive incl. subdirs). No code run. Never self-reviewed.

## Claims (3)
1. **Queue grew, sign-off still zero.** 393 top-level JOBs; 354 mention pending-review, 349 `status: done-unreviewed`, 393 `reviewer: ravi`. Frontmatter `plan_ready:` is `no` in all ~149 files carrying the field (138 plain `no` + variants); `plan_ready: yes` hits are prose stating the count is 0 — actual frontmatter yes = **0**. Vs N-413 (273 pending, 17:33): +81 pending-mention files in ~13 min; production still outruns review.
2. **Oldest age is a floor, not exact.** Oldest mtimes cluster 2026-12-11 20:24 UTC (15:24 EST) — a sync/copy stamp, not authorship — so oldest pending (e.g. JOB-ctx-sync-observe-1520, JOB-ctx-w-b005/b006) is **≥2h22m** old at 17:46 EST and likely older. Dashboard age from mtime understates; use frontmatter/HQ timestamps.
3. **Frontmatter schema drift persists.** Only 21 files carry `effective: pending-review`, ~149/393 carry `plan_ready:`, status values include done/done-partial/blocked/pending/`?`; duplicate id N-113 still present. Script counts by any single field undercount the queue — canonical-field backfill (N-402 v2) still owed, pending Ravi ruling.

gaps_closed=0, duplicates=0, plan_ready=no.

STATS: `N-494,DOC,17:46,17:47,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,ravi-fix,393 JOBs 354 pending-mention plan_ready-yes 0`
