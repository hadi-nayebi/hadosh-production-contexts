---
id: N-834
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

# N-834 CODE ALL — stats recount delta vs N-818

Method: Python parse of frontmatter (incl. indented nested keys, e.g. `review.wrong`, matching N-818) in all `JOB-*.md` in this directory, counted 2026-12-11 ~19:33 EST, before this file; `kind` falls back to legacy `family`. Parallel batch landing during count, so totals are a snapshot.

## Claims (3)
1. Total 735 JOB files (+17 vs N-818's 718 pre-file count; +16 net new since N-818 itself landed). By status: done-unreviewed 691 (+17 vs N-818), done 29, done-partial-unreviewed 7, done-partial 3, pending 2, ? 2, blocked 1 (rest unchanged). By kind/family: W 231, CODE 228 (+5), DOC 200 (+5), REVIEW 40 (+5), ? 26, FIX 5, SYNC 3 (+2), OBSERVE-SYNC 1, N-CTX-2-CRITIQUE 1.
2. Field sums (coverage in parens): claims 321 (107 files; +51 claims, +17 reporting files vs N-818), verified 0 (109; +17 coverage), wrong 9 (220 incl. 96 non-numeric `?`; unchanged sum — still N-176:2, N-177:3, N-190:4 nested under `review:`), duplicates 4 (341; +17 coverage), gaps_closed 12 (341; +17 coverage). plan_ready: no 484 normalized (+17 vs N-818), absent 251, yes 0. Coverage warning stands: most legacy files lack claims/verified/plan_ready, so sums are not comparable across all 735 without coverage.
3. IDs: 702 files carry `N-<n>` ids (+17 vs N-818), max N-831, duplicate id N-113 (2 files) unchanged; remaining 33 files carry legacy `JOB-…` ids (30) or no id (3), unchanged. Present above N-818: N-819, N-820, N-821, N-822, N-823, N-824, N-825, N-827, N-828, N-829, N-830, N-831 (plus N-813–N-816, missing at N-818, have since landed). Missing in 819–833: N-826, N-832, N-833 (in-flight/other lanes) — this job is N-834.

Blocker: none for recount. Dashboard truth unchanged: verified 0, plan_ready 0, wrong 9, 691/735 done-unreviewed — volume pending Ravi review, not effective progress.
