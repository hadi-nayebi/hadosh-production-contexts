---
id: N-413
row: DOC-REVIEW-AGE
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:35 EST"
attempts: 1
report: JOB-doc-review-age-n413.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:32"
end: "17:35"
branch: muse/sz-jobs
plan_ready: no
---

# N-413 DOC review-age audit — oldest pending-review + age buckets (read-only grep/read, no code run)

ARC: ALL — queue-age only; no beat/picture/voice claimed, nothing reviewed or validated by this pass. Scope: `JOB-*.md` in this directory containing `pending-review` (273 files), aged from frontmatter `updated:` date as of 2026-12-11 17:33 EST. Max 3 claims:

1. **Oldest pending-review is N-107, ~2h11m old.** `JOB-nctx2-critique-v11.md` (id N-107): frontmatter `updated: "2026-12-11 15:24 EST"`, `end: "2026-12-11 15:22 EST"`, status `?`, review reviewer ravi / effective pending-review. Age at 17:33 = 129m from `updated`, 131m from `end`. Next-oldest cohort is the six other files stamped 15:24 (incl. N-105 `JOB-ctx-sync-observe-1520.md`, N-109 `JOB-ctx-w-b005.md`). No pending-review JOB carries an `updated` date before 2026-12-11 15:24.
2. **Age buckets (by `updated`, 270 dated unique files + 3 undated = 273): ≤15m: 108 · 16–30m: 66 · 31–60m: 36 · 61–120m: 0 · >120m: 60 · no `updated`: 3.** So 174/273 (64%) are ≤30m old — the queue is mostly fresh churn — but 60 (22%) have sat >2h with a completely empty 61–120m band: nothing was stamped 15:33–16:48, i.e. the old cohort was never drained before the 16:49+ wave buried it. Review throughput, not production, is the binding constraint; oldest-first draining would clear the >120m cohort before touching the ≤30m majority.
3. **Date quality limits precision — do not quote ages tighter than ±10m for the old cohort.** (a) N-107 has a second body `updated: 2026-12-11T15:22-05:00` at line 60 (271 `updated` lines over 270 dated files; counted once above). (b) The 3 undated files (`JOB-ctx-w-b055-critique.md` N-119, `JOB-ctx-w-b056.md` N-120, `JOB-ctx-w-b059.md` N-123) have `end: 15:27` — by end-time they belong in >120m, making it effectively 63. (c) Stamps cluster implausibly (60 files in 15:24–15:32, then a 77m gap), consistent with backfill/migration stamping rather than completion times, so `updated`-age is a floor on true waiting time, not the wait itself. Fix for Ravi to rule on: age from `end:` (present even in undated files), one `updated` per file, and an escalation threshold — none set here.

Gaps: Ravi review of all 273 (incl. this file) OPEN; escalation threshold OPEN; `end:`-based re-ageing not done. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-413,ALL,DOC,17:32,17:35,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
