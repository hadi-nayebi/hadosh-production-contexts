---
id: N-854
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

# N-854 CODE ALL — stats recount delta vs N-847

Method: Python parse of frontmatter (incl. indented nested keys, e.g. `review.wrong`, matching N-847) in all `JOB-*.md` in this directory, counted 2026-12-11 ~19:35 EST, before this file; `kind` falls back to legacy `family`; `plan_ready: "no"` normalized to `no`. Parallel batch landing during count, so totals are a snapshot.

## Claims (3)
1. Total 755 JOB files (+7 vs N-847's 748 pre-file count; +6 net new since N-847 itself landed). By status: done-unreviewed 711 (+7 vs N-847), done 29, done-partial-unreviewed 7, done-partial 3, pending 2, ? 2, blocked 1 (rest unchanged). By kind/family: CODE 234 (+3), W 231, DOC 206 (+2), REVIEW 45 (+1), ? 26, SYNC 6 (+1), FIX 5, OBSERVE-SYNC 1, N-CTX-2-CRITIQUE 1.
2. Field sums (coverage in parens): claims 381 (127 files; +21 claims, +7 reporting files vs N-847), verified 0 (129; +7 coverage), wrong 9 (240 incl. 96 non-numeric `?`; unchanged sum — still N-176:2, N-177:3, N-190:4 nested under `review:`), duplicates 4 (361; +7 coverage), gaps_closed 12 (361; +7 coverage). plan_ready: no 504 normalized (+7 vs N-847), absent 251, yes 0. Coverage warning stands: most legacy files lack claims/verified/plan_ready, so sums are not comparable across all 755 without coverage.
3. IDs: 722 files carry `N-<n>` ids (+7 vs N-847), max N-856, duplicate id N-113 (2 files) unchanged; remaining 33 files carry legacy `JOB-…` ids (30) or no id (3), unchanged. Present above N-847: N-848, N-850, N-851, N-856. Missing in 848–855: N-849, N-852, N-853, N-855 (in-flight/other lanes) — this job is N-854.

Blocker: none for recount. Dashboard truth unchanged: verified 0, plan_ready 0, wrong 9, 711/755 done-unreviewed — volume pending Ravi review, not effective progress. Local-only until shared GitHub/HQ push (parent sync job).
