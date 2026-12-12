---
id: N-677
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
updated: "2026-12-11 18:18 EST"
branch: muse/sz-jobs
---
# DOC audit: review-queue age update 6 (N-677)

Read-only grep of `ravi-fix/JOB*.md` frontmatter (`status:`/`updated:`), no project code run. Snapshot 18:17 EST; counts move under concurrent workers (574 total / 530 done-unreviewed already by 18:18:09). Update to N-668, not a repeat of its claims.

CLAIMS (3, 0 duplicates):
1. **Queue = 529 done-unreviewed of 573 JOB files (92%)** at 18:17 EST, plus 7 `done-partial-unreviewed` = 536 unreviewed; only 29 `done`, 3 `done-partial`, 2 `pending`, 1 `blocked`, 2 `status: ?`. Vs N-668's 522/566 at 18:16: **+7 done-unreviewed and +7 total in ~1 min, `done` frozen at 29** — sixth consecutive audit (N-613→N-641→N-650→N-659→N-668→N-677) with 100% unreviewed inflow, zero review outflow visible in `status:`.
2. **Aging wave moved down a bucket; old tail still frozen**: buckets at 18:17 EST: >2h 52 (unchanged), 1–2h 108 (unchanged), 30–60m 183 (was 177, +6), <30m 172 (was 169, +3), future-dated 0 (was 2), no usable time 14 (=529). Oldest dated still the 15:24 EST cluster, now ~2h54m old (sync/copy floor, true age ≥ that). Inflow is now stacking in 30–60m faster than <30m — that cohort hits 1–2h within ~30 min unless review drains.
3. **Future-dating cleared only by the clock, stamp defects unchanged**: the 2 files stamped 18:17 EST in N-668 are no longer future at 18:18, and no file is stamped ≥18:19 — but that is time catching up, not writers fixing stamping. The 14 no-usable-time stamps among done-unreviewed (12 missing `updated:`, 2 date-only) and 11 ISO `T`-format stamps persist exactly; dashboard age remains silently wrong/absent for those 25 regardless of queue size.

GAPS: Ravi review throughput vs continued inflow remains the binding constraint — triage/batch sign-off ruling needed from Ravi/Hadi, not worker-resolved. gaps_closed=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: N-677,ALL,DOC,18:17,18:18,1,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y
