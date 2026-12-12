---
id: N-707
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
---

# N-707 DOC — dashboard STATS-NOEMA sync gap: local vs shared + exact sync steps

Read-only grep of `JOB*.md` in this directory + `STATS-noema.csv` head/tail,
~18:31 EST 2026-12-11. No project code run. Live snapshot (±a few, workers landing).

## Claims (max 3)

1. **Three denominators, none synced.** Local now: 609 `JOB*.md`
   (565 `done-unreviewed`, 29 `done`, 7+3 partial, rest pending/blocked/?)
   and local `STATS-noema.csv` 191 lines = 190 data rows, max id N-665
   (tail-verified) — already ~419 JOB files with no local STATS row,
   consistent with N-698's 600-vs-190 census (`JOB-doc-stats-gap-n698.md`).
   Shared last-known (sz-jobs clone, stale ~16:53 EST, NOT live head):
   `STATS-NOEMA.csv` 16 rows (yes 4/no 3/pending-review 9, plan_ready no 16)
   and only 3 `owner: noema` ctx rows vs 142 local docs then
   (`JOB-dashboard-n241.md`). Gap has since widened, not closed: quoting
   any one count as "jobs done" is false; plan_ready yes = 0 everywhere cited.

2. **Exact sync steps (in order, append-only).** (a) Freeze snapshot of
   local `STATS-noema.csv` + shared `STATS-NOEMA.csv` at live head (re-read,
   don't trust the 16:53 clone). (b) Build id set from JOB frontmatter
   recursively, both schemas (`id/kind` and `family/stage/review`;
   alias `id->job, owner->agent, family->pass` per `JOB-doc-dashboard-n630.md`),
   dedupe by id, flag dup ids (e.g. N-113, N-698) instead of double-appending.
   (c) For each missing id, emit one row in the shared 19-col format
   (`JOB-dashboard-stats.md` header; local csv is 24-col — map, don't copy
   raw), values only from frontmatter/HQ row, `?` where unrecorded.
   (d) Post rows in HQ; Ravi appends accepted rows to shared
   `STATS-NOEMA.csv` / assigns CTX_JOBLIST ids (`JOB-dashboard-stats.md`
   CONDENSE) — Noema does not self-append to the shared ledger.
   (e) Claim-by-commit going forward: claim row in shared repo before
   dispatch, append STATS row as each job lands (`JOB-dashboard-n241.md`,
   `JOB-doc-dashboard-n372.md`), so the gap stops regrowing.

3. **Sync must not manufacture review.** Backfilled rows keep
   `effective: pending-review`, `reviewer: ravi`, `verified_ok/wrong: 0`,
   `plan_ready: no`; missing fields stay `?`, never 0/no (N-630 claim 3).
   Acceptance (reviewer ≠ owner): shared row count = distinct local JOB
   ids in scope, 0 duplicate job values, 0 orphans (cf. N-119/N-120/N-123
   in N-698), spot-check ≥9 rows field-by-field vs JOB frontmatter, and
   re-running the sync appends 0 rows (idempotent; backfill method in
   `JOB-doc-stats-backfill-n386.md`). Until Ravi accepts, status stays
   done-unreviewed, plan_ready no, gaps_closed 0.

STATS: `N-707,ALL,DOC,18:31,18:32,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
