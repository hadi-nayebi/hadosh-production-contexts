---
id: N-698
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

# N-698 DOC — STATS sync gap census (read-only)

Scope: `hidden_files/ravi-fix/JOB*.md` + `STATS-noema.csv` only, grep/read
only at ~18:26 EST 2026-12-11. No project code run, no STATS edit.
Counts are a live snapshot — other workers were landing JOB files during
the grep (600 JOB files at first count), so treat totals as ±a few.

## Claims (max 3)

1. **STATS undercounts the work by ~2/3.** 600 `JOB*.md` files vs 190 rows
   in `STATS-noema.csv` (189 unique `job` values; `N-113` duplicated).
   Matching on frontmatter `id` OR filename stem, only 187 JOB files are
   represented in STATS; **414 JOB files have no STATS row**. Of the 567
   distinct `N-*` ids in JOB frontmatter, **411 are absent from STATS**.
   STATS tops out at N-665 while JOB ids already reach N-697 (pre-N-698).
   Any dashboard built on STATS-noema.csv alone therefore misses most
   done-unreviewed work (556 of the JOB files carry that status).
2. **The rows that do exist are not clean either.** 3 STATS jobs match no
   JOB id or stem (`N-119`, `N-120`, `N-123` — orphans). 3 status
   mismatches on id-matched rows, incl. `N-241` = `running` in STATS vs
   `done-unreviewed` in its JOB file, and `N-113` appearing as the id of
   two different JOB files with opposite done/done-partial statuses in
   file vs STATS. `plan_ready` is `no`/`"no"` in 349 JOB files, absent in
   251, `yes` in **0**; in STATS it is `no` ×101 and `?` ×89.
3. **Schema drift is why a naive frontmatter→STATS sync would silently
   drop fields.** Frontmatter key census over the JOB files: `status`
   ~601, `id` 598, `beat` 597, but `kind` only 226, `plan_ready` 350,
   `reviewer` 340, `json_writes` 279, `duplicates`/`gaps_closed` 207 —
   while ~377 files use the other schema (`family`/`stage`/`row`/`review`)
   with no `kind` at all. A sync script must handle both schemas (and
   quoted `"no"`), or it will manufacture `?` rows like the 139 `?` in
   STATS `new_items`/`duplicates`/`gaps_closed` already present.

## Not done / owed

- No STATS edit made (per task); backfilling 414 rows + fixing N-113/N-241
  + the 3 orphans is owed to whoever owns STATS sync, with Ravi review.
- plan_ready: no. gaps_closed: 0. Not self-reviewed; reviewer: ravi.
