---
id: N-650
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
updated: "2026-12-11 18:14 EST"
branch: muse/sz-jobs
---
# DOC audit: review-queue age update 3 (N-650)

Read-only grep of `ravi-fix/JOB*.md` frontmatter (`status:`/`updated:`), no project code run. Snapshot 18:14 EST; counts move under concurrent workers. Update to N-641 (18:12 EST), not a repeat of its claims.

CLAIMS (3, 0 duplicates):
1. **Queue = 507 done-unreviewed of 551 JOB files (92%)**, plus 7 `done-partial-unreviewed` = 514 unreviewed. Vs N-641's 493/537 at 18:12 EST: **+14 done-unreviewed and +14 total files in ~2 min, zero drained** — third consecutive audit (N-613→N-641→N-650) where inflow is 100% unreviewed and no review outflow is visible in `status:`.
2. **Old tail frozen for the third audit**: >2h bucket still exactly 52, oldest dated still the 15:24 EST cluster, now 2h50m old at 18:14 EST (sync/copy floor, true age ≥ that). Buckets: >2h 52, 1–2h 88, 30–60m 186, <30m 166, future-dated 1, no usable time 14 (=507). All net growth remains in the <2h buckets; nothing aged >2h has been reviewed off.
3. **New timestamp defect: 1 future-dated file** — JOB-doc-root-include-n647 stamped `2026-12-11 18:15 EST`, ahead of the 18:14 snapshot — alongside the unchanged 14 with no usable time (12 missing `updated:`, 2 date-only) and 11 ISO `T`-format stamps among done-unreviewed. Age parsers must now handle missing, date-only, ISO-T, and future stamps, or dashboard age is silently wrong in four ways.

GAPS: Ravi review throughput vs ~7/min inflow remains the binding constraint — triage/batch sign-off ruling needed from Ravi/Hadi, not worker-resolved. gaps_closed=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: N-650,ALL,DOC,18:13,18:14,1,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y
