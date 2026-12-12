---
id: N-776
beat: ALL
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-776 CODE ALL — stats recount delta vs N-767

Method: Python parse of top-level frontmatter in all `JOB-*.md` in this directory (672 files before this file; `kind` falls back to legacy `family`).

## Claims (3)
1. Total 672 JOB files (+9 vs N-767's 663 pre-file count; +8 net new files since N-767 itself landed). By status: done-unreviewed 628 (+9), done 29, done-partial-unreviewed 7, done-partial 3, pending 2, blocked 1, `?` 2. By kind/family: W 231, DOC 189 (+1), CODE 183 (+8), REVIEW 35, `?`/(none) 26 (unchanged once N-767's split 23+3 is merged), FIX 5, OBSERVE-SYNC 1, SYNC 1, N-CTX-2-CRITIQUE 1.
2. Field sums (coverage in parens): claims 132 (44 files; +27 claims, +9 reporting files vs N-767), verified 0 (46), wrong 0 (46), duplicates 4 (278), gaps_closed 12 (278). plan_ready: no 421 (+9), absent 251, yes 0. Coverage warning from N-767 stands: most legacy files lack claims/verified/wrong/plan_ready, so sums are not comparable across all 672 without coverage.
3. IDs: 640 files carry `N-<n>` ids, max N-767, latest run N-756…N-767 contiguous, duplicate id N-113 (2 files) unchanged; remaining 32 files carry legacy `JOB-…` ids (29) or no id (3). N-768…N-775 not in this dir yet (in-flight/other lanes) — this job is N-776.

Blocker: none for recount. Dashboard truth unchanged: verified 0, plan_ready 0, 628/672 done-unreviewed — volume pending Ravi review, not effective progress.
