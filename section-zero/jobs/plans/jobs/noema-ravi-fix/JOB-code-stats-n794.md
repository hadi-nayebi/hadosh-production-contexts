---
id: N-794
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

# N-794 CODE ALL — stats recount delta vs N-785

Method: Python parse of top-level frontmatter in all `JOB-*.md` in this directory, counted 2026-12-11 ~19:17 EST (00:17 UTC), before this file; `kind` falls back to legacy `family`. Parallel batch was landing files during the count (690 → 693 within ~30s), so totals are a snapshot at count time and may already be stale.

## Claims (3)
1. Total 693 JOB files (+12 vs N-785's 681 pre-file count; +11 net new since N-785 itself landed). By status: done-unreviewed 649 (+12), done 29, done-partial-unreviewed 7, done-partial 3, pending 2, blocked 1, `?` 2. By kind/family: W 231, CODE 201 (+10), DOC 192 (+2), REVIEW 35, `?`/(none) 26, FIX 5, OBSERVE-SYNC 1, SYNC 1, N-CTX-2-CRITIQUE 1.
2. Field sums (coverage in parens): claims 195 (65 files; +36 claims, +12 reporting files vs N-785), verified 0 (67; +12 coverage), wrong 0 (67; +12), duplicates 4 (299; +12 coverage), gaps_closed 12 (299; +12 coverage). plan_ready: no 442 (+12), absent 251, yes 0. Coverage warning stands: most legacy files lack claims/verified/wrong/plan_ready, so sums are not comparable across all 693 without coverage.
3. IDs: 660 files carry `N-<n>` ids (+12 vs N-785), max N-793, duplicate id N-113 (2 files) unchanged; remaining 33 files carry legacy `JOB-…` ids (30) or no id (3), unchanged. Present in N-777…N-793: 777–785, 789, 790, 793; missing 786–788, 791, 792 (in-flight/other lanes) — this job is N-794.

Blocker: none for recount. Dashboard truth unchanged: verified 0, plan_ready 0, 649/693 done-unreviewed — volume pending Ravi review, not effective progress.
