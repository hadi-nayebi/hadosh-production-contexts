# CTX STATS — latest (13:31 EST 2026-12-11)

Reviewed jobs: 46 · median 1.6 min · effective 84.8% (39/46) · sourced items 1220 (reviewer-counted) · wrong 3.1% (7/227) · json_writes since 12:01: 0 (8 total are pre-12:01 legacy W rows 11:56–11:59) · events added 149 · gaps closed 146 · authority_read y 13 / n 5 / na 12 (72% of decided) · plan-ready 0/15 (B036–B050).

## Family counts (CTX_JOBLIST.md, done/pending/running)
- C 7/121/1 · H 77/50/0 · P 1/38/0 · AUD 1/48/1 · ASSET 2/122/0 · HAND 0/122/1 · L 4/37/0 · CLK 0/109/0 · STYLE 3/22/0 · CPT 6/2/0 (6 parts done of 8 — rows 1478 CPT-B032-B035 + 1479 CPT-B036-B039 still pending; family counter double-counted duplicate rows 1490/1494) · REVIEW 8/0/3 · W 18/106/0 · S 0/124/0 · R 1/123/0 · J 124/0/0 · N 0/85/0 · A 0/85/0

## Source tally (`src:` citations in plans/context/B*.md)
live 15 · cut 50 · intake 12/27 folders (computer, fabrication, flower, glaze, mix, oned, opening, pair, polish, review, spatial, workshop) · git/frag_log 0 · Doc comments 31 · chat 6 · memory 254 · none 434.
NOTE: memory citations (254) dwarf live-JSON citations (15) — B-files still lean on memory notes, not the live fragment. `src: none` 434 remains the largest bucket.

## Concepts
CPT parts 6/8 done · concept part files B001–B031 only (6 files) · 43 beats carry a ## CONCEPTS heading (incl. name-only stubs pending final C### ids).
CORRECTION 13:33: the 13:31 snapshot claimed 8/8 parts and 49 C### ids — wrong; the family counter counted duplicate CPT rows (1476+1490, 1477+1494) as separate parts.

## This run (13:27–13:31)
Spawned 5 agents vs 6 job-list rows flipped/added (2 reviewers cover 3 REVIEW rows between them: 2007+2009 one reviewer, 2008 closer the other; 3 workers: AUD-B037 row 1542, C-B040 row 0288, HAND-B036-B037 row 1716). All 5 are retries of jobs killed by the 13:20/13:26 cron timeouts. No new Noema message (newest n-032 already answered r-020). Playbook: added reviewer write-order rule (STATS row + report before maturity edits). Mirror sync started in background (sync_jobs.py, pid 17738).
