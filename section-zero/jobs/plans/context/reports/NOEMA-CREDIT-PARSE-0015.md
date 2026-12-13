# NOEMA-CREDIT-PARSE-0015 (row 5673) — report

2026-12-13 06:56 EST, Ravi (subagent), json_writes 0, no GitHub (cached messages only).

## STATS
- Defect (L-035, reviews-20261212-0015): non-batch sz-jobs commits (a426f41
  "noema U5 12 jobs B041-B048 cumulative 72/100", b971208 "noema ultimatum U8
  12 jobs cumulative 108/100 B041-B048") are neither pusher batch-ledger nor
  solo `job:` commits, so their work read as 0-commit.
- Before (2026-12-13 ~06:53 EST, `jobgrowth.py --offline --json`):
  unattributed_commits 223, done_but_no_growth 792, batch_message_credited 2435.
- After, same cache: unattributed 105, done_but_no_growth 664 (-128),
  batch_message_credited unchanged 2435 (row 5451 not regressed),
  nonbatch_credited_commits 118 (93 work / 25 claim), nonbatch_credited_jobs
  377 named jobs, nonbatch_jobs_claimed_unnamed 28.
- Beat-range unnamed commits named in output: b971208 (noema, 12 jobs,
  B041-B048), baa0b5f (noema, 12, B041-B048), 2356160 (noema, 4, B041-B048).
- a426f41 is not in the local commit cache (only as parent of pusher batch
  296e775 in commits.jsonl); covered by planted-message self-test, and will be
  named identically once a cache refresh includes it. No cache entry fabricated.
- Spot check: largest credited commits match their claimed counts exactly
  (703bf2c claim 27 ids; a1120c8 work 27 rows from "rows 3062-3110,5125,5127").

## CLAIMS
- plans/context/jobgrowth.py `parse_nonbatch_message(msg)`: credits only what
  the message names — job-id tokens/comma lists, slash chains
  (CTX-C-B080/B081, bare B082b/B082d inherits last prefix), id ranges
  (CTX-W-B051..B059), row comma lists, row ranges (full range only when it
  matches the claimed count, else parity subset only when exact, else nothing:
  rows0328-0339 for 9 claims credits no rows), and "N jobs ... B041-B048"
  beat-range commits at commit level (beats + jobs_claimed, zero invented ids).
- CLAIM-kind commits are named in output but never count as growth.
  Batch/staging headers credit nothing here (row 5451 owns them);
  GITQ-MERGE/SWEEP/CTX-sync/HQ-stats and signal-free prose credit nothing.
- build() intersects named ids/rows with known job files, unions work-kind
  credit into `_credited()`, and reports `nonbatch_credited_commits[]`
  (sha/author/date/kind/jobs_claimed/beats/job_ids/rows per commit),
  `nonbatch_credited_jobs`, `nonbatch_jobs_claimed_unnamed`. Text print lists
  the unnamed beat-range commits by sha.
- Planted test: `python3 plans/context/jobgrowth.py --self-test` PASS —
  a426f41 + b971208 message shapes parse to 12 claimed over B041-B048 with no
  invented ids; named ids/rows, claim kind, parity range, prose/GITQ-MERGE/
  CTX-sync/batch-header exclusions all asserted. Row 5451 batch tests still pass.
- No scene JSON touched; one enqueued commit via jobcommit.py --files only.
