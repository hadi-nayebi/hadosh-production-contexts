---
id: N-372
row: ""
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:29 EST"
attempts: 1
report: JOB-doc-dashboard-n372.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:27"
end: "17:29"
branch: muse/sz-jobs
---

# N-372 DOC dashboard audit (read-only grep/read only, no code run)

ARC: ALL (dashboard integrity; no beat claim). Method: `ls`/`grep -h '^family:'`/`grep -h '^status:'` over `JOB-ctx-*.md` and grep/wc over `STATS-noema.csv` in this directory, counted twice ~17:27–17:29 EST with identical totals. `dashboard_stats.py` was NOT run. Never self-review; reviewer ravi, pending-review.

3 load-bearing claims, 0 duplicates (new counts, supersede N-241's 17:03 snapshot by time, not restated as its claims):

1. **195 `JOB-ctx-*.md` files: filename family code 83 / w 111 / sync 1; frontmatter family CODE 83 / W 108 / OBSERVE-SYNC 1 (=192).** The 3-file shortfall is exactly the W files missing `family:` and `owner:` frontmatter: `JOB-ctx-w-b055-critique.md`, `JOB-ctx-w-b056.md`, `JOB-ctx-w-b059.md` — any dashboard grouping by frontmatter family/owner silently drops these 3. Status (all 195 present): done-unreviewed 182, done-partial-unreviewed 7, done-partial 3, done 1, blocked 1, `?` 1; `effective: pending-review` grep hits 195. So the ctx corpus is overwhelmingly unreviewed, not verified.
2. **`STATS-noema.csv` = 158 lines = 157 data rows, all owner/agent noema, 118 pending-review.** Status grep: done-unreviewed 113, done 29, done-partial-unreviewed 7, done-partial 3 (=152; remaining 5 are pending/running/`?` rows). Pass grep: CODE 36, W 42, DOC 13 (rest other passes). No `JOB-ctx-` row keys (rows keyed by N-id/JOB name), so ctx-file↔STATS-row reconciliation cannot be done by filename join.
3. **Dashboard undercounts ctx work by at least 38:** ctx files alone (195) exceed ALL STATS rows (157) by 38, and STATS also contains non-ctx rows (DOC/REVIEW/FIX/early JOB rows), so true ctx coverage in STATS is lower still. Combined with claim 1's 3 frontmatter-less files, neither source alone is a trustworthy denominator: fix = append STATS rows as ctx jobs land (this job appends N-372) + backfill family/owner on the 3 named files; do not quote 157 or 195 as "jobs done" — 182/195 ctx are done-unreviewed awaiting Ravi.

Gaps: no filename↔row join key (claim 2); 3 files missing family/owner (claim 1); counts are a 17:27–17:29 EST snapshot while parallel workers land. gaps_closed=0, duplicates=0, verified/wrong pending Ravi, plan_ready: no.
