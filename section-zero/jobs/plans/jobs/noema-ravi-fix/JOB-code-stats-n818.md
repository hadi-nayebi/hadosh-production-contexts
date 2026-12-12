---
id: N-818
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

# N-818 CODE ALL — stats recount delta vs N-812

Method: Python parse of frontmatter (incl. indented nested keys, e.g. `review.wrong`, matching N-812) in all `JOB-*.md` in this directory, counted 2026-12-11 ~19:31 EST, before this file; `kind` falls back to legacy `family`. Parallel batch landing during count, so totals are a snapshot.

## Claims (3)
1. Total 718 JOB files (+2 vs N-812's 716 pre-file count; +1 net new since N-812 itself landed: N-817). By status: done-unreviewed 674 (+2 vs N-812), done 29, done-partial-unreviewed 7, done-partial 3, pending 2, ? 2, blocked 1 (rest unchanged). By kind/family: W 231, CODE 223 (+1), DOC 195 (+1), REVIEW 35, ? 26, FIX 5, OBSERVE-SYNC 1, N-CTX-2-CRITIQUE 1, SYNC 1.
2. Field sums (coverage in parens): claims 270 (90 files; +6 claims, +2 reporting files vs N-812), verified 0 (92; +2 coverage), wrong 9 (203 incl. 96 non-numeric `?`; unchanged sum — still N-176:2, N-177:3, N-190:4 nested under `review:`), duplicates 4 (324; +2 coverage), gaps_closed 12 (324; +2 coverage). plan_ready: no 467 normalized (+2 vs N-812), absent 251, yes 0. Coverage warning stands: most legacy files lack claims/verified/plan_ready, so sums are not comparable across all 718 without coverage.
3. IDs: 685 files carry `N-<n>` ids (+2 vs N-812), max N-817, duplicate id N-113 (2 files) unchanged; remaining 33 files carry legacy `JOB-…` ids (30) or no id (3), unchanged. Present above N-812: N-817 only. Missing in 813–817: N-813, N-814, N-815, N-816 (in-flight/other lanes) — this job is N-818.

Blocker: none for recount. Dashboard truth unchanged: verified 0, plan_ready 0, wrong 9, 674/718 done-unreviewed — volume pending Ravi review, not effective progress.
