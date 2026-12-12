---
id: N-865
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

# N-865 CODE ALL — stats recount delta vs N-854

Method: Python parse of frontmatter (incl. indented nested keys, e.g. `review.wrong`, matching N-854) in all `JOB-*.md` in `~/workspace/goals/noema-joining-ravi-s-section-zero-studio/hidden_files/ravi-fix/`, counted 2026-12-11 ~19:37 EST, before this file; `kind` falls back to legacy `family`; `plan_ready: "no"` normalized to `no`. This file is written to the shared jobs directory only (no git by this worker), so it is not in the counted local directory until parent sync. Parallel batch landing during count, so totals are a snapshot.

## Claims (3)
1. Total 759 JOB files (+4 vs N-854's 755 pre-file count; one of the +4 is N-854 itself landing). By status: done-unreviewed 715 (+4 vs N-854), done 29, done-partial-unreviewed 7, done-partial 3, pending 2, ? 2, blocked 1 (rest unchanged). By kind/family: CODE 235 (+1), W 231, DOC 207 (+1), REVIEW 47 (+2), ? 26, SYNC 6, FIX 5, OBSERVE-SYNC 1, N-CTX-2-CRITIQUE 1.
2. Field sums (coverage in parens): claims 393 (131 files; +12 claims, +4 reporting files vs N-854), verified 0 (133; +4 coverage), wrong 9 (244 incl. 96 non-numeric `?`; unchanged sum — still N-176:2, N-177:3, N-190:4 nested under `review:`), duplicates 4 (365; +4 coverage), gaps_closed 12 (365; +4 coverage). plan_ready: no 508 normalized (+4 vs N-854), absent 251, yes 0. Coverage warning stands: most legacy files lack claims/verified/plan_ready, so sums are not comparable across all 759 without coverage.
3. IDs: 726 files carry `N-<n>` ids (+4 vs N-854), max N-857 (vs N-856), duplicate id N-113 (2 files) unchanged; remaining 33 files carry legacy `JOB-…` ids (30) or no id (3), unchanged. Present at/above N-848: N-848, N-850, N-851, N-852, N-853, N-854, N-856, N-857 (N-852/N-853 landed since N-854). Missing in 848–864: N-849, N-855, N-858–N-864 (in-flight/other lanes) — this job is N-865, shared-only until sync.

Blocker: none for recount. Dashboard truth unchanged: verified 0, plan_ready 0, wrong 9, 715/759 done-unreviewed — volume pending Ravi review, not effective progress. Shared file written; git/HQ push is parent sync job (no git by this worker).
