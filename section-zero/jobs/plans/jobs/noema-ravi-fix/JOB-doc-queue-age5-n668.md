---
id: N-668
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
updated: "2026-12-11 18:17 EST"
branch: muse/sz-jobs
---
# DOC audit: review-queue age update 5 (N-668)

Read-only grep of `ravi-fix/JOB*.md` frontmatter (`status:`/`updated:`), no project code run. Snapshot 18:16 EST (buckets at that minute); counts move under concurrent workers. Update to N-659 (18:16 EST), not a repeat of its claims.

CLAIMS (3, 0 duplicates):
1. **Queue = 522 done-unreviewed of 566 JOB files (92%)**, plus 7 `done-partial-unreviewed` = 529 unreviewed; only 29 `done`, 3 `done-partial`, 2 `pending`, 1 `blocked`, 2 `status: ?`. Vs N-659's 511/555: **+11 done-unreviewed and +11 total within ~1 min, still zero drained** — fifth consecutive audit (N-613→N-641→N-650→N-659→N-668) with 100% unreviewed inflow and no review outflow visible in `status:` (`done` frozen at 29 across N-659→N-668).
2. **Old tail frozen for the fifth audit, 1–2h bucket swelling**: >2h still exactly 52, oldest dated still the 15:24 EST cluster, now ~2h52m old (sync/copy floor, true age ≥ that). Buckets at 18:16 EST: >2h 52, 1–2h 108 (was 99, +9), 30–60m 177 (was 180), <30m 169 (was 166), future-dated 2, no usable time 14 (=522). Aging alone is feeding the 1–2h bucket faster than inflow adds to <30m — the >2h tail will jump unless review starts draining.
3. **Future-dating recurred immediately**: 2 files stamped `2026-12-11 18:17 EST` (JOB-doc-rejected-n652, JOB-doc-superseded-n653) were already on disk at the 18:16:55 EST snapshot — writers keep stamping a completion minute not yet reached, so the N-659 "cleared" state lasted <1 min. The 14 no-usable-time stamps (12 missing `updated:`, 2 date-only) and 11 ISO `T`-format stamps among done-unreviewed persist unchanged; dashboard age stays silently wrong for those regardless.

GAPS: Ravi review throughput vs continued inflow remains the binding constraint — triage/batch sign-off ruling needed from Ravi/Hadi, not worker-resolved. gaps_closed=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: N-668,ALL,DOC,18:16,18:17,1,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y
