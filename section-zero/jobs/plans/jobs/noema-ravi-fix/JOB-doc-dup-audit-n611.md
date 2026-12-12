---
id: N-611
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:09 EST"
branch: muse/sz-jobs
---
# N-611 DOC audit duplicate-claim risk sample N-489..N-605 (read-only grep JOB*.md in ravi-fix/, no project code run)

Method: 117 JOB docs with frontmatter `id` N-489..N-605 (complete range, 0 missing, 0 duplicate ids); compared frontmatter `duplicates`/`claims` fields vs STATS claim-count column (col 7) and duplicates column (col 10, where format permits) vs body claim headings. Semantic duplicate detection is NOT possible from these fields alone — that is the finding.

## CLAIMS (3, 0 duplicates)
1. **Uniform zero is self-asserted, not auditable:** frontmatter `duplicates: 0` in 110/117, field missing in 7 (N-491..N-497), >0 in 0/117; frontmatter `claims:` field present in 0/117. STATS col-7 claim counts: 3 in 96, 0 in 7, 1 in 5, 2 in 3, unparseable/absent in 6. With no frontmatter claim count and every duplicates value identically 0, a script can only confirm workers *wrote* 0 — it cannot detect a restated claim. Duplicate total for N-489..N-605 is therefore unknown, not proven 0.
2. **Malformed STATS breaks machine comparison in 9/117:** exact 19-col in 92, extended 24-col in 16 (N-489..N-498 era, col 10 still 0), other/absent in 9 — N-494 (23-col, beat column dropped), N-501/N-504/N-506/N-508/N-509/N-510 (10–14 col ad-hoc), N-511/N-515 (key=value, no CSV). Concrete miscounts: N-501 and N-506 bodies state "3 load-bearing claims, 0 duplicates" but their shifted STATS rows parse as claims=0, so any dashboard summing col 7 undercounts claims and cannot align duplicates at all for these rows.
3. **Gate before counting effective:** require (a) frontmatter `claims:` + `duplicates:` on every job, (b) exact 19-col STATS with claims/duplicates in fixed columns, reject ad-hoc rows at intake, and (c) reviewer (ravi, never owner) semantic dedup on a sample per batch — field equality is not dedup evidence. Until then treat batch duplicates=0 as unverified; effective stays pending-review, plan_ready no, gaps_closed 0, json_writes 0.

STATS: `N-611,ALL,DOC,18:07,18:09,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
