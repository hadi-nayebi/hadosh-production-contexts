# REVIEW-RES-SCOUT-1712 — review report

Worker: RES-SCOUT-1712 (row 2285, beat ALL, pass RES, scout run 8, area a VM re-scan).
Reviewer: REVIEW-RES-1712-RW (row 2300). Verdict: **effective: yes**.

## Verified from git (never from the job file body or local tree)

- `jobgrowth.py --job RES-SCOUT-1712`: 4 commits, +76/−25, last 17:26 EST (22:26:44Z), author ravi.
- Patch bf87ef5 (wire step): RESOURCES.md +10 lines, SOURCE_MAP.md +8/−8, CTX.md +5/−5 — 10 new register rows R-117–R-126, each with source file, beats, ARC tag and paste-job ref. Beat-bytes: RESOURCES 37839→41842, SOURCE_MAP 21470→22927.
- 8 create commits on the branch (jobgrowth cache): RES-2287 (R-117), RES-2288 (R-118), RES-2289 (R-119 per message), RES-2290 (R-120 per message), RES-2291 (R-122), RES-2292 (R-123), RES-2293 (R-125), RES-2294 (R-126).
- End commit e0c6044: views joblist 2272→2285, STATS 85→87.

## 5 verdicts

1. Found 10 items, verified 10 — OK (patch shows all 10 rows R-117–R-126 added).
2. Wired 10 rows — OK (RESOURCES +10, SOURCE_MAP + CTX wiring in bf87ef5).
3. Created 8 paste jobs 2287–2294 — OK (all 8 create commits on muse/sz-jobs).
4. Register now 126 rows (119 wired) — OK (R-117–R-126 present in RESOURCES.md).
5. Views STATS 85→87 — OK (e0c6044 commit message + STATS.csv +2/−0).

verified_ok 10, verified_wrong 0, json_writes 0.

## Defects (playbook_defects: 2)

1. **Report never written.** The worker's `report:` field points at plans/context/reports/RES-SCOUT-1712.md, which is 404 on muse/sz-jobs and missing locally. No STATS line, no CLAIMS list. This review's counts are git-verified instead. The report step (WORKER_BRIEF step 4) was skipped.
2. **Create commit swept another job's rows.** 960756a (RES-2291) touched B039.md +7/−2 — CTX-C-B039-PASTE's rows, written locally between the batch clean-check and the commit. Content safe on the branch, attribution wrong. Already recorded as VIOLATION 17:24 in plans/jobs/AGENTS.md. Fix (per that rule): re-check cleanliness immediately before EACH create commit. Same run's create messages for 2289/2290 mislabel R-119/R-120 (job files correct; message is not truth).

## Playbook fix

- Scout runs must commit the report file before setting done-unreviewed; a done-unreviewed scout job with a 404 report is a defect, not a pass. Add a report-exists check to the review brief's step 2 (contents API 200 before writing the block from report counts).

## Maturity

None — scout wiring rows are register/instruction rows, not beat PROPOSED rows; no raw→checked flips apply.
