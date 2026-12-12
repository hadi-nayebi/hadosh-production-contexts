---
id: N-659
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
updated: "2026-12-11 18:16 EST"
branch: muse/sz-jobs
---
# DOC audit: review-queue age update 4 (N-659)

Read-only grep of `ravi-fix/JOB*.md` frontmatter (`status:`/`updated:`), no project code run. Snapshot ~18:15–18:16 EST; counts move under concurrent workers. Update to N-650 (18:14 EST), not a repeat of its claims.

CLAIMS (3, 0 duplicates):
1. **Queue = 511 done-unreviewed of 555 JOB files (92%)**, plus 7 `done-partial-unreviewed` = 518 unreviewed; only 29 `done`, 3 `done-partial`, 2 `pending`, 1 `blocked`, 2 `status: ?`. Vs N-650's 507/551 at 18:14 EST: **+4 done-unreviewed and +4 total in ~2 min, still zero drained** — fourth consecutive audit (N-613→N-641→N-650→N-659) with 100% unreviewed inflow and no review outflow visible in `status:`.
2. **Old tail frozen for the fourth audit, middle aging up**: >2h bucket still exactly 52, oldest dated still the 15:24 EST cluster, now ~2h52m old (sync/copy floor, true age ≥ that). Buckets at 18:16 EST: >2h 52, 1–2h 99 (was 88), 30–60m 180 (was 186), <30m 166 (unchanged), no usable time 14 (=511). The 1–2h bucket grew +11 purely by aging — tomorrow's >2h tail is already queued unless review starts draining.
3. **Future-dated defect cleared by the clock, not by a fix**: the 1 file stamped 18:15 EST flagged in N-650 is no longer future-dated at 18:16 EST (future bucket now 0), but its stamp was still written ahead of creation-time snapshot — writers are stamping completion times they haven't reached. The 14 no-usable-time stamps (missing/date-only) persist unchanged, so dashboard age remains silently wrong for those regardless.

GAPS: Ravi review throughput vs continued inflow remains the binding constraint — triage/batch sign-off ruling needed from Ravi/Hadi, not worker-resolved. gaps_closed=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: N-659,ALL,DOC,18:15,18:16,1,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y
