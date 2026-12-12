---
id: N-613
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
updated: "2026-12-11 18:08 EST"
branch: muse/sz-jobs
---
# DOC audit: review-queue age update (N-613)

Read-only grep of `ravi-fix/JOB*.md` frontmatter (`status:`/`updated:`/`id:`), no project code run. Update to N-494 (17:46 EST), not a repeat of its claims.

CLAIMS (3, 0 duplicates):
1. **Queue = 466 done-unreviewed of 510 JOB files (91%)**, plus 7 `done-partial-unreviewed` = 473 unreviewed total. Vs N-494's 349 done-unreviewed / 393 total at 17:46 EST: **+117 done-unreviewed in ~21 min** — production still outruns Ravi review by a wide margin; this file itself adds one more.
2. **Oldest dated done-unreviewed: 15:24 EST cluster (N-109 JOB-ctx-w-b005, N-110, N-111, N-112, N-113) = 2h43m old at 18:07 EST.** Age buckets by frontmatter `updated:`: >2h: 52, 1–2h: 67, 30–60m: 175, <30m: 158, no usable time: 14. Per N-494 the 15:24 stamp is a sync/copy floor, so true oldest age is ≥2h43m.
3. **Exact oldest is unprovable for 14 files**: 12 done-unreviewed lack `updated:` entirely (e.g. N-472, N-473, N-475, N-488, N-494, N-496, N-497) and 2 are date-only (N-512, N-519). Canonical-field backfill still owed before any dashboard age number can be trusted as exact.

GAPS: Ravi review throughput vs +117/21min inflow is the binding constraint — triage/batch sign-off ruling needed from Ravi/Hadi, not worker-resolved. gaps_closed=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: N-613,ALL,DOC,18:07,18:08,1,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y
