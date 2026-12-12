---
id: N-641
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
updated: "2026-12-11 18:12 EST"
branch: muse/sz-jobs
---
# DOC audit: review-queue age update 2 (N-641)

Read-only grep of `ravi-fix/JOB*.md` frontmatter (`status:`/`updated:`), no project code run. Update to N-613 (18:08 EST), not a repeat of its claims.

CLAIMS (3, 0 duplicates):
1. **Queue = 493 done-unreviewed of 537 JOB files (92%)**, plus 7 `done-partial-unreviewed` = 500 unreviewed total. Vs N-613's 466/510 at 18:08 EST: **+27 done-unreviewed in ~4 min, zero drained** — every new file landed unreviewed; inflow rate is accelerating, not stabilising.
2. **Old tail is not draining**: >2h bucket unchanged at 52 since N-613; oldest dated still the 15:24 EST cluster = 2h48m old at 18:12 EST (sync/copy floor, true age ≥ that). Full buckets by `updated:`: >2h 52, 1–2h 79, 30–60m 186, <30m 164, no usable time 14 (=493). All growth is in the <2h buckets.
3. **Timestamp hygiene still blocks exact age**: 14 done-unreviewed have no usable time (12 missing `updated:`, 2 date-only — unchanged since N-613, backfill not done), and 10 more use ISO `T`-format (`2026-12-11T17:04-05:00`) that space-separated parsers silently drop, undercounting dated files by 10.

GAPS: Ravi review throughput vs +27/4min inflow remains the binding constraint — triage/batch sign-off ruling needed from Ravi/Hadi, not worker-resolved. gaps_closed=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: N-641,ALL,DOC,18:12,18:12,1,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y
