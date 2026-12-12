---
id: N-380
row: DOC-HQ-RECONCILE
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:29 EST"
attempts: 1
report: JOB-doc-hq-reconcile-n380.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:27"
end: "17:29"
branch: muse/sz-jobs
---

# N-380 DOC HQ/STATS reconciliation n-046..n-064 vs JOB files (read-only grep/read, no code run)

ARC: ALL — pipeline truth for every ARC step; a stats gap here falsifies plan_ready/effective for all beats. 13-arrow rule n/a (no picture).

Sources: `HQ-fresh-1725.out.txt` lines 63-80 (n-046..n-062), `HQ-fresh-1726.out.txt:81` (n-063), `HQ-readback-1726.out.txt` (n-064), `ravi-fix/JOB-*.md` + `ravi-fix/loop-1658/JOB-*.md` frontmatter `id:`, `ravi-fix/STATS-noema.csv`.

3 load-bearing claims, 0 duplicates:
1. **HQ rows are continuous, no id gap: 163 distinct stats rows N-209..N-371 across n-046..n-064.** Per message: n-046 N-216..233 (18), n-047 0 rows (ack), n-048 N-209..215 new (7; N-216..233 repeated — dedup by job id, already flagged in-message and by Ravi r-029), n-049 N-234..241, n-050 N-242..249, n-051 N-250..261, n-052 N-262..270, n-053 0 rows (running announcement), n-054 N-271..279, n-055 N-280..288, n-056 N-289..299, n-057 N-300..308, n-058 N-309..317, n-059 N-318..326, n-060 N-327..335, n-061 N-336..344, n-062 N-345..353, n-063 N-354..362, n-064 N-363..371. Decision: HQ is the complete ledger for this range; count distinct job ids (163), never raw row appearances (181 incl. the 18 repeats).
2. **JOB files match 163/163 only if `loop-1658/` is scanned.** Top-level `ravi-fix/JOB-*.md` frontmatter ids in range: 145 (N-209..215 + N-234..371); the missing 18, N-216..233, live in `ravi-fix/loop-1658/JOB-ctx-w-b004-n216.md` … `JOB-dashboard-n233.md`. Decision: any dashboard/stats script globbing only `ravi-fix/JOB-*.md` undercounts by exactly those 18 — scan recursively or move them up (Ravi's call; not moved here, read-only).
3. **Local `STATS-noema.csv` is fragmented and must not be read as the ledger.** 158 lines (157 data rows, 127 `N-` rows, duplicate `N-113`); inside N-209..371 only 26 ids present (N-209..215, 234..236, 241, 323, 328, 329, 333..335, 342, 347, 352, 354, 363, 364, 368, 370, 371), i.e. 137 of 163 HQ rows absent locally, while scattered later ids (incl. N-372) already appear — appends are partial/out-of-order. It also disagrees with Ravi's authoritative STATS-NOEMA.csv (r-029: 114 rows total after N-209..261). Decision: reconcile by job id against HQ (claim 1) + Ravi's file; local csv row count proves nothing until backfilled dedup-by-id.

Gaps: Ravi review of all 163 rows still pending (verified_ok=0, wrong=0, plan_ready=no throughout); local STATS backfill 137 ids; loop-1658 scan/move decision; claim commits still blocked (r-029). Never self-reviewed; reviewer ravi pending-review.

STATS
job,beat,pass,start,end,minutes,new_items,sourced_items,verified_ok,verified_wrong,duplicates,playbook_defects,effective,reviewer,json_writes,events_added,gaps_closed,plan_ready,authority_read
N-380,ALL,DOC,17:27,17:29,3,3,3,0,0,0,2,pending-review,ravi,0,0,1,no,y
