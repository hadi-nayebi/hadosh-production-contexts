---
id: N-812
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

# N-812 CODE ALL — stats recount delta vs N-803

Method: Python parse of frontmatter (incl. indented nested keys, e.g. `review.wrong`, matching N-803's corrected wrong count) in all `JOB-*.md` in this directory, counted 2026-12-11 ~19:27 EST, before this file; `kind` falls back to legacy `family`. Parallel batch landing during count, so totals are a snapshot.

## Claims (3)
1. Total 716 JOB files (+17 vs N-803's 699 pre-file count; +16 net new since N-803 itself landed). By status: done-unreviewed 672, done 29, done-partial-unreviewed 7, done-partial 3, pending 2, ? 2, blocked 1 (done-unreviewed +17 vs N-803, rest unchanged unless shown). By kind/family: W 231, CODE 222, DOC 194, REVIEW 35, ? 26, FIX 5, OBSERVE-SYNC 1, N-CTX-2-CRITIQUE 1, SYNC 1 (CODE +15, DOC +2 vs N-803).
2. Field sums (coverage in parens): claims 264 (88 files; +51 claims, +17 reporting files vs N-803), verified 0 (90; +17 coverage), wrong 9 (201 incl. 96 non-numeric `?`; unchanged sum — still N-176:2, N-177:3, N-190:4 nested under `review:`), duplicates 4 (322; +17), gaps_closed 12 (322; +17). plan_ready: no 465 normalized (+17 vs N-803), absent 251, yes 0. Coverage warning stands: most legacy files lack claims/verified/plan_ready, so sums are not comparable across all 716 without coverage.
3. IDs: 683 files carry `N-<n>` ids (+17 vs N-803), max N-811, duplicate id N-113 (2 files) unchanged; remaining 33 files carry legacy `JOB-…` ids (30) or no id (3), unchanged. Present above N-803: N-804, N-805, N-806, N-807, N-808, N-809, N-810, N-811. Missing in 795–811: none (in-flight/other lanes) — this job is N-812.

Blocker: none for recount. Dashboard truth unchanged: verified 0, plan_ready 0, wrong 9, 672/716 done-unreviewed — volume pending Ravi review, not effective progress.
