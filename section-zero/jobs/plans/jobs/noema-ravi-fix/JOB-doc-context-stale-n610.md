---
id: N-610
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
updated: "2026-12-11 18:09 EST"
branch: muse/sz-jobs
---
# Context-file staleness audit (N-610) — sources_read counter

Read-only grep of `sz-jobs/section-zero/jobs/plans/context/B[0-9]*.md` (130 beat files incl. ALT/letter variants; BLOCKERS.md excluded). No project code run.

Counts by nominal beat range (files / sources_read=0 / >0 / field missing):
- B001–B020: 20 / 20 / 0 / 0
- B021–B040: 20 / 16 / 4 / 0
- B041–B060: 22 / 10 / 10 / 2 (B060-ALT-a/b missing)
- B061–B080: 20 / 8 / 0 / 12
- B081–B100: 40 / 14 / 0 / 26 (variant files inflate this range)
- B101–B109: 8 / 5 / 0 / 3
- Total: 130 / 73 zero / 14 nonzero / 43 missing. Nonzero only B036–B039, B041–B050 (values 6–12).

CLAIMS (3, 0 duplicates):
1. The counter is stale/unmaintained, not evidence sources were unread: all 73 zero files and all 43 missing-field files contain `src:` citations in body, and zero files' `updated` stamps cluster 15:39–16:34, before later primary W passes — so sources_read=0 must not gate plan_ready or trigger re-reads by itself.
2. Coverage is inverted vs need: the only maintained counters are B036–B050; B001–B035 are uniformly 0 and B051–B109 have zero nonzero counters (43/43 of missing-field files are B060+ variants/beats), so any dashboard rollup by this field will falsely show early/late beats untouched.
3. Fix is mechanical, Ravi-owned: backfill sources_read from each file's distinct `src:` citations (or drop the field and derive it in stats tooling), and add the field to the 43 variant files — worker must not hand-edit 130 context files or self-certify counts.

GAPS: OPEN — Ravi to choose backfill-vs-derive and apply/assign; until then treat sources_read as unreliable metadata. gaps_closed=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: N-610,ALL,DOC,18:07,18:09,2,3,0,0,0,0,0,pending-review,ravi,0,0,0,no,y
