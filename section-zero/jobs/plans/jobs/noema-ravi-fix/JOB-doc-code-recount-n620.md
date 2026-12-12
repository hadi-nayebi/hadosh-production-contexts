---
id: N-620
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
# N-620 DOC audit CODE coverage recount B001-B111 (read-only grep of JOB-ctx-code-*.md in ravi-fix/, no project code run)

Method: 131 files matching `JOB-ctx-code-*.md`; frontmatter `beat/status/kind/family/owner/branch/plan_ready` grepped and counted. No project code executed, no JSON writes.

## CLAIMS (3, 0 duplicates)
1. **Beat coverage is complete but file count is inflated:** 111/111 beats B001–B111 present at least once, in 131 files. Exactly 20 beats are duplicated — B049–B068 each have 2 files (an unnumbered `JOB-ctx-code-bNNN.md` plus `JOB-ctx-code-bNNN-nNNN.md`); B001–B048 and B069–B111 have exactly 1 each (91 singletons + 20×2 = 131). Dashboard must count 111 unique CODE beats, not 131 jobs of progress, and Ravi must pick which B049–B068 file is canonical per beat.
2. **Status is uniformly unreviewed, nothing plan-ready:** 129/131 `done-unreviewed`; the only exceptions are the unnumbered duplicates `JOB-ctx-code-b049.md` (`done-partial-unreviewed`) and `JOB-ctx-code-b052.md` (`done-partial`). `plan_ready: yes` = 0/131; explicit `plan_ready: no` in only 57/131 (74 files omit the field, so absence must be read as no, never as ready). Coverage ≠ verified: effective remains pending Ravi review for the whole set.
3. **Frontmatter schema is split, ingest must normalize:** kind is recorded as `family: CODE` in 115 files vs `kind: CODE` in 17 (1 file has both, 0 have neither); `owner:` missing in 6 files (B036, B038, B039, B040, B042, B048 numbered files), `branch:` missing in 7 (those 6 plus B032), and branch splits 95 `muse/sz-jobs` / 29 `muse/sz-noema-ctx`. A parser keying only on `kind:`/`owner:`/`branch:` undercounts CODE coverage by up to 114 files.

Reviewer ravi pending-review; never self-review; plan_ready no; gaps_closed 0; duplicates 0 (this audit's claims; the 20 duplicate beat files above are the finding, not duplicate claims).

STATS: `N-620,ALL,DOC,18:08,18:09,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
