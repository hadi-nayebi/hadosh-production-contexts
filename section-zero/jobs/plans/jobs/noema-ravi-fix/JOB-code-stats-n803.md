---
id: N-803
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

# N-803 CODE ALL — stats recount delta vs N-794

Method: Python parse of top-level frontmatter in all `JOB-*.md` in this directory, counted 2026-12-11 ~19:21 EST, before this file; `kind` falls back to legacy `family`. Parallel batch may land files during/after count, so totals are a snapshot.

## Claims (3)
1. Total 699 JOB files (+6 vs N-794's 693 pre-file count; +5 net new since N-794 itself landed). By status: done-unreviewed 655 (+6), done 29, done-partial-unreviewed 7, done-partial 3, pending 2, blocked 1, `?` 2. By kind/family: W 231, CODE 207 (+6), DOC 192, REVIEW 35, `?`/(none) 26, FIX 5, OBSERVE-SYNC 1, SYNC 1, N-CTX-2-CRITIQUE 1.
2. Field sums (coverage in parens): claims 213 (71 files; +18 claims, +6 reporting files vs N-794), verified 0 (73; +6 coverage), duplicates 4 (305; +6), gaps_closed 12 (305; +6). plan_ready: no 448 normalized (444 bare + 4 quoted `"no"`; +6 vs N-794's 442), absent 251, yes 0. CORRECTION to N-794: wrong is 9, not 0 — N-176 wrong:2, N-177 wrong:3, N-190 wrong:4 (all predate N-794); wrong coverage 184 files incl. many `?` values, vs N-794's 67 numeric-only coverage. Coverage warning stands: most legacy files lack claims/verified/plan_ready, so sums are not comparable across all 699 without coverage.
3. IDs: 666 files carry `N-<n>` ids (+6 vs N-794), max N-794, duplicate id N-113 (2 files) unchanged; remaining 33 files carry legacy `JOB-…` ids (30) or no id (3), unchanged. The +6 are N-786, N-787, N-788, N-791, N-792 (missing at N-794, now landed) plus N-794 itself. Missing N-795…N-802 (in-flight/other lanes) — this job is N-803.

Blocker: none for recount. Dashboard truth unchanged: verified 0, plan_ready 0, wrong 9 (corrected), 655/699 done-unreviewed — volume pending Ravi review, not effective progress.
