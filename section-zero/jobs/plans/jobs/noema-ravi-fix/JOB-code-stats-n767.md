---
id: N-767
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

# N-767 CODE ALL — stats/dashboard recount

Method: Python parse of top-level frontmatter keys in all `JOB-*.md` in this directory (663 files before this file; 0 parse failures). `kind` falls back to legacy `family` when `kind` absent.

## Claims (3)
1. Total 663 JOB files. By status: done-unreviewed 619, done 29, done-partial-unreviewed 7, done-partial 3, pending 2, blocked 1, `?` 2. By kind/family: W 231, DOC 188, CODE 175, REVIEW 35, `?` 23, FIX 5, (none) 3, OBSERVE-SYNC 1, SYNC 1, N-CTX-2-CRITIQUE 1.
2. Field sums (top-level only, coverage in parens): claims 105 (35 files report it), verified 0 (37), wrong 0 (37), duplicates 4 (269), gaps_closed 12 (269). plan_ready: no 412 (incl. quoted "no" 4), absent 251, yes 0. So dashboard sums are NOT comparable across all 663 — most legacy files lack claims/verified/wrong/plan_ready; coverage must be shown or backfilled.
3. Latest numeric ids: N-749…N-758 (max N-758); 660 ids present, 659 unique, duplicate id N-113 (2 files). Gap: ids N-759…N-766 not in this dir yet (in-flight/other lanes) — this job is N-767.

Blocker: none for recount. Dashboard truth: verified 0, plan_ready 0 — volume is unreviewed (619/663 done-unreviewed), pending Ravi review.
