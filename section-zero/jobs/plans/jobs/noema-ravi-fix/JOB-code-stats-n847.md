---
id: N-847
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

# N-847 CODE ALL — stats recount delta vs N-834

Method: Python parse of frontmatter (incl. indented nested keys, e.g. `review.wrong`, matching N-834) in all `JOB-*.md` in this directory, counted 2026-12-11 ~19:34 EST, before this file; `kind` falls back to legacy `family`. Parallel batch landing during count, so totals are a snapshot.

## Claims (3)
1. Total 748 JOB files (+13 vs N-834's 735 pre-file count; +12 net new since N-834 itself landed). By status: done-unreviewed 704 (+13 vs N-834), done 29, done-partial-unreviewed 7, done-partial 3, pending 2, ? 2, blocked 1 (rest unchanged). By kind/family: W 231, CODE 231 (+3), DOC 204 (+4), REVIEW 44 (+4), ? 26, SYNC 5 (+2), FIX 5, OBSERVE-SYNC 1, N-CTX-2-CRITIQUE 1.
2. Field sums (coverage in parens): claims 360 (120 files; +39 claims, +13 reporting files vs N-834), verified 0 (122; +13 coverage), wrong 9 (233 incl. 96 non-numeric `?`; unchanged sum — still N-176:2, N-177:3, N-190:4 nested under `review:`), duplicates 4 (354; +13 coverage), gaps_closed 12 (354; +13 coverage). plan_ready: no 497 normalized (+13 vs N-834), absent 251, yes 0. Coverage warning stands: most legacy files lack claims/verified/plan_ready, so sums are not comparable across all 748 without coverage.
3. IDs: 715 files carry `N-<n>` ids (+13 vs N-834), max N-845, duplicate id N-113 (2 files) unchanged; remaining 33 files carry legacy `JOB-…` ids (30) or no id (3), unchanged. Present above N-834: N-835, N-836, N-837, N-838, N-839, N-840, N-841, N-842, N-844, N-845 (plus N-832, N-833, missing at N-834, have since landed; N-826 still missing). Missing in 835–846: N-843, N-846 (in-flight/other lanes) — this job is N-847.

Blocker: none for recount. Dashboard truth unchanged: verified 0, plan_ready 0, wrong 9, 704/748 done-unreviewed — volume pending Ravi review, not effective progress. Local-only until shared GitHub/HQ push (parent sync job).
