---
id: N-695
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
updated: "2026-12-11 18:25 EST"
branch: muse/sz-jobs
---
# DOC audit: review-queue age update 8 (N-695)

Read-only grep of `ravi-fix/JOB*.md` frontmatter (`status:`/`updated:`), no project code run. Snapshot before this file, buckets aged to 18:25 EST. Update to N-686 (`JOB-doc-queue-age7-n686.md`, 18:22 EST), not a repeat of its claims.

CLAIMS (3, 0 duplicates vs N-686):
1. **Queue = 547 done-unreviewed of 591 JOB files (93%)**, plus 7 `done-partial-unreviewed` = 554 unreviewed; only 29 `done`, 3 `done-partial`, 2 `pending`, 1 `blocked`, 2 `status: ?`. Vs N-686's 538/582: **+9 done-unreviewed and +9 total, `done` frozen at 29 for the eighth consecutive audit** (N-613→N-641→N-650→N-659→N-668→N-677→N-686→N-695) — inflow still 100% unreviewed, zero review outflow visible in `status:`.
2. **Growth now lands entirely in the 1–2h bucket**: at 18:25 EST, >2h 52 (unchanged), **1–2h 155 (was 145, +10)**, 30–60m 178 (unchanged), <30m 148 (was 149, −1), no usable time 14 (=547). Files >1h old: 207 (38% of done-unreviewed) vs 197 at N-686; the flat 30–60m count despite 3 min of aging means that bucket is being refilled from <30m as fast as it drains upward. Oldest dated still the 15:24 EST cluster, now ~3h01m old (sync/copy floor, true age ≥ that).
3. **Inflow arrives as same-minute batches, then stamp silence**: the 9 files added since N-686 are exactly the N-678–N-686 batch, all stamped `2026-12-11 18:22 EST` (`JOB-doc-b036-045-n678.md` … `JOB-doc-queue-age7-n686.md`), and no JOB file is stamped 18:23–18:25 — so between batches the newest stamp lags wall-clock and dashboard age of the next batch will jump, not creep (grep cannot separate paused writers from lagging stamps). Stamp defects: 14 no-usable-time among done-unreviewed (12 missing `updated:`, 2 date-only) + 12 ISO `T`-format among all JOB files (was 11 at N-686).

GAPS: Ravi review throughput vs inflow+maturation remains binding — triage/batch sign-off ruling needed from Ravi/Hadi, not worker-resolved; stamp-lag vs writer-pause indistinguishable by frontmatter grep alone. gaps_closed=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: N-695,ALL,DOC,18:23,18:25,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y
