---
id: N-785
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

# N-785 CODE ALL — stats recount delta vs N-776

Method: Python parse of top-level frontmatter in all `JOB-*.md` in this directory (681 files before this file; `kind` falls back to legacy `family`).

## Claims (3)
1. Total 681 JOB files (+9 vs N-776's 672 pre-file count; +8 net new files since N-776 itself landed). By status: done-unreviewed 637 (+9), done 29, done-partial-unreviewed 7, done-partial 3, pending 2, blocked 1, `?` 2. By kind/family: W 231, CODE 191 (+8), DOC 190 (+1), REVIEW 35, `?`/(none) 26, FIX 5, OBSERVE-SYNC 1, SYNC 1, N-CTX-2-CRITIQUE 1.
2. Field sums (coverage in parens): claims 159 (53 files; +27 claims, +9 reporting files vs N-776), verified 0 (55; +9 coverage), wrong 0 (55; +9), duplicates 4 (287; +9 coverage), gaps_closed 12 (287; +9 coverage). plan_ready: no 430 (+9), absent 251, yes 0. Coverage warning stands: most legacy files lack claims/verified/wrong/plan_ready, so sums are not comparable across all 681 without coverage.
3. IDs: 648 files carry `N-<n>` ids (+8 vs N-776), max N-776, N-768…N-776 now present/contiguous, duplicate id N-113 (2 files) unchanged; remaining 33 files carry legacy `JOB-…` ids (30, +1) or no id (3) — so one of the 9 new files carries a legacy id, not an N-id. N-777…N-784 not in this dir yet (in-flight/other lanes) — this job is N-785.

Blocker: none for recount. Dashboard truth unchanged: verified 0, plan_ready 0, 637/681 done-unreviewed — volume pending Ravi review, not effective progress.
