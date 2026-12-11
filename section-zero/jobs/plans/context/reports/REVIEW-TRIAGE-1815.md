# REVIEW-TRIAGE-1815 (row 2386) — reviewer REVIEW-TRIAGE-1815-RW, 2026-12-11 18:26–18:31 EST
Worker job TRIAGE-1815 (row 2339). Block written first (commit 39116cd), verified after. Effective: **yes**. No amend needed.

1. **OK** — 1,131 files have `status: deferred` (grep jobs/ctx/*.md); 0 of them lack `deferred_reason:`.
2. **OK** — plans/ is not a local git clone, so checked by code + current state instead of git log: triage_1815.py builds the defer list only from `status == 'pending'` rows (line 84) and asserts `^status: pending$` before rewriting (line 126); Noema-owned and STD/STD-T are put in `untouched` (lines 91–92). Current deferred set: 0 noema-owned, 0 STD/STD-T. Running/claimed/done-unreviewed rows feed `inflight` only (lines 79–81).
3. **OK (10/10)** — sample (seed 2386): CTX-C-B038-SHEET (B038 cut already met = True); CTX-CODE-B094-CONCEPT, CTX-H-B009-R113, CTX-H-B001-B005, CTX-CALLBACK-2017, CTX-AUD-B001-R2201, CTX-HAND-B034>B035 (row still missing but a kept pending job covers it: CTX-W-B094a, CTX-H-B009, CTX-H-B001, CTX-W-B107, CTX-AUD-B001, CTX-HAND-B033>B034); CTX-S-B064, CTX-H2-B007, CTX-A-B099 (story / second pass / old 9-pass: not score_beat rows). Caveat: CTX-CALLBACK-2017 carries ending-specific content (2017 callback, ARC-17) that a generic W-B107 pass may not pick up — revive it once ARC-17 beat files exist.
4. **OK (10/10)** — kept pending sample: CTX-HAND-B085>B086, CTX-AUD-B078, CTX-ASSET-B077, CTX-AUD-B005, CTX-CLK-B060, CTX-W-B020, CTX-ASSET-B020, CTX-C-B003, CTX-AUD-B015, CTX-C-B086e — score_beat() shows each one's row = False for its beat. (CTX-AUD-B078 is row 2359, created 18:22 after triage, so the report's "audio B071–B078 uncovered" figure is now partly covered; that's not a contradiction.)
5. **OK** — jobstats.py prints `deferred: 1131` as its own status bucket and leaves it out of the owner count (line 35); jobviews.py and jobcommit.py regexes include `deferred`. Dispatcher B: state.py line 63 picks from `pending` only; mkjob.py line 33 won't claim anything that isn't pending.

Totals now (jobstats 18:27): pending 841, deferred 1131, done 189→190, reviewed 99.

playbook fix: when a triage defers a "duplicate" row that has job-specific content in its body (e.g. CTX-CALLBACK-2017), put the covering job's id in deferred_reason (`covered_by: CTX-W-B107`) so it can be revived if that job doesn't take the content in.
