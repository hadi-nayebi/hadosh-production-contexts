# CTX stats — 2026-12-11 14:29 EST (ctx loop run 14:24)
Lease 8 (HQ hq-20261211-1422). RUNNING rows 6 at write time (5 CODE + 1 DOC; S-B038/S-B039 and REVIEW-CLOSE-G-B042-B036-B037 flipped done by the parallel dispatcher during this run).

## This run
- Spawned 2: CTX-CODE-B048 (row 2024, retry of 14:15 interrupt, no report existed) + CTX-DOC-B046-050 (row 2048). Rows flipped under flock.
- NOT spawned: reviewer for G-B036/G-B037 — other dispatcher already holds row 2073 REVIEW-CLOSE-G-B042-B036-B037 (RUNNING 14:24, flipped done during this run).
- No stale rows (>10 min): all RUNNING rows started 14:22–14:26.
- Noema: pull_hq.sh ran; no new n-03x messages (latest n-030/031/032 already handled in r-018/r-019). No reply owed this run.
- Playbook: no "playbook fix:" in reviews since last run — CTX.md untouched.
- Mirror: sync_jobs.py started in background (timeout 200).

## Totals (STATS.csv, 67 reviewed rows)
- Reviewed jobs 67 · median 1.6 min · effective 49/67 = 73.1% · sourced items 1374 (reviewer-counted) · wrong 10/324 = 3.1%
- json_writes since 12:01 = 0 (all 8 nonzero rows are 11:56–11:59, before the OBSERVE-only rule)
- Events added 161 · gaps closed 168 · authority_read y 25/37 (67.6%)
- Plan-ready 0/15 (no B*.md first lines contain `plan_ready: yes`)
- Done rows (deduped by job id): 217 · running 6–7 (lease measure)

## Family counts (CTX_JOBLIST.md, done = plain "done" only; duplicate rows counted once)
- CODE: done 8 · partial 1 · skipped 2 · pending 19 · running 5
- DOC: done 2 · pending 4 · running 1
- S: done 4 (incl. S-B038/S-B039 just landed) · pending 120 · blocked 120 (needs C+W 74 · C+W+H 32 · C 11)
- HAND: done 0 · pending 122 · blocked 120 (needs C B035/B040/B041)
- W: done 17 · pending 106 · W2 blocked 106 (needs W)
- H: done 4 · partial 1 · pending 48 · H2 blocked 35 (needs H)
- CPT: done 9 · pending 1 · parts 6/8 files (B001–B031; B032–B035/B036–B040 parts missing)
- G: done 2 (+G1 1, G2 2) · CLK done 0 · pending 109 · L done 4 · pending 37 · STYLE done 3 · pending 22
- REVIEW: done 25 · running 1

## Blockers (BLOCKERS.md, regenerated 14:24)
- S 0 unblocked / 120 blocked (top: needs C+W) · HAND 2 unblocked / 120 blocked · CODE 9 done / 35 total · DOC 2 done / 7 total · W2 0/106 · H2 0/35 · N+A 0/106

## Source tally (src: citations in plans/context/B*.md)
- live 16 · cut 62 · intake 26 (+other intake-folder cites: flower/glaze/review/oned/workshop etc.) · code (.py file:line) 215 · git/frag_log ~10 · Doc 13 · chat 26 (incl. hadi-chat 13:52 walkthrough) · memory 181 · none 430 · other (final_script/spec.json/CLOCK/agents notes) ~600
- Intake folders cited: flower, glaze, review, oned, workshop, computer, pair, spatial — 8 of 27 named folders
- Concepts: 6 part files in plans/knowledge/concepts/ · beats with `## CONCEPTS` 47

## Spawned vs rows (must match)
- Spawned this run 2 · rows flipped/added by this run 2 (2024, 2048) · match yes. Row 2073 reviewer was the other dispatcher's, not mine.
