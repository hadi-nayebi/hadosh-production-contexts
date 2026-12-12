---
id: N-686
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
updated: "2026-12-11 18:22 EST"
branch: muse/sz-jobs
---
# DOC audit: review-queue age update 7 (N-686)

Read-only grep of `ravi-fix/JOB*.md` frontmatter (`status:`/`updated:`), no project code run. Snapshot 18:20 EST, buckets aged to 18:22 EST. Update to N-677 (18:17 EST), not a repeat of its claims.

CLAIMS (3, 0 duplicates):
1. **Queue = 538 done-unreviewed of 582 JOB files (92%)**, plus 7 `done-partial-unreviewed` = 545 unreviewed; only 29 `done`, 3 `done-partial`, 2 `pending`, 1 `blocked`, 2 `status: ?`. Vs N-677's 529/573: **+9 done-unreviewed and +9 total in ~3 min, `done` frozen at 29 for the seventh consecutive audit** (N-613→N-641→N-650→N-659→N-668→N-677→N-686) — inflow still 100% unreviewed, zero review outflow visible in `status:`.
2. **Bucket migration now dominates inflow**: at 18:22 EST, >2h 52 (unchanged), **1–2h 145 (was 108, +37)**, 30–60m 178 (was 183, −5), <30m 149 (was 172, −23), no usable time 14 (=538). The <30m/30–60m cohorts N-677 warned about crossed into 1–2h en masse — the queue is not just growing, it is maturing: 197 files (37% of done-unreviewed) are now >1h old vs 160 five minutes ago. Oldest dated still the 15:24 EST cluster, now ~2h58m old (sync/copy floor, true age ≥ that).
3. **Stamp silence after future-dating**: newest `updated:` among done-unreviewed is 18:18 EST — none stamped 18:19–18:22, yet 9 files arrived since N-677, so new files carry pre-batch stamps ≤18:18 and dashboard age for them is overstated by their write lag (grep cannot separate paused writers from lagging stamps). Stamp defects unchanged: 14 no-usable-time (12 missing `updated:`, 2 date-only) + 11 ISO `T`-format = 25 files with wrong/absent dashboard age.

GAPS: Ravi review throughput vs inflow+maturation remains binding — triage/batch sign-off ruling needed from Ravi/Hadi, not worker-resolved; stamp-lag vs writer-pause indistinguishable by frontmatter grep alone. gaps_closed=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: N-686,ALL,DOC,18:20,18:22,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y
