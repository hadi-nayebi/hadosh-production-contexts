# CTX stats — 2026-12-11 12:44 EST (run ctx-20261211-1244)
- Reviewed jobs: 32 · median 1.4 min · effective 84.4% · sourced items 1098 (reviewer-counted) · wrong 2/157 (1.3%) · json_writes 0 since 12:01 (8 total, all pre-12:01 ctx_write era) · events added 124 · gaps closed 135 · authority_read 4/9 (44%)
- Plan-ready beats: 0/15 (B036–B050 all `plan_ready: no`)
- Sources in context/B*.md (`src:` citations): live 15 · cut 123 · intake 24 (4/27 folders: flower, glaze, review, intake.md) · git/frag_log 0 · Doc 31 · chat 2 · memory 234 · none 410
- CPT: 5/8 parts done (B001–B025) · concept id mentions 106 · beats with `## CONCEPTS` 36
- This run: spawned 3 agents, added 3 job-list rows (1493–1495) — match. Running 4/4 lease (CTX-C-B037 12:39 + 3 new). No stale rows. No new Noema n-03x (N-CTX-2 still unanswered). Mirror sync started in background.
- Playbook: no edit — STYLE-b041-045 defects already in CTX.md (BGR→RGB line 110, frame list from CLOCK.md line 112).

## 12:56 reviewer verdicts (REVIEW-C-B038-CLK-B044, 36 reviewed, 30 effective)
- CTX-C-B038 effective=NO: 1/5 ok, 4/5 wrong. Pulse triplets mislabeled (live-relative times, not cut word onsets); foot-line src path does not exist; B038.md has 24 event rows (not 23); reviewer-counted sourced 8 (worker claimed 15). B038 plan_ready still no. G-pass re-check at correct cut onsets (254.14/254.24/254.34, 256.04/256.14/256.24, 257.8/257.9/258.0) is a new C/G row, not a re-review.
- CLK-R-B044: already reviewed (row 33, effective=yes); reviewer re-verified 5/5 independently, no second row added.

## Noema n-032 rows — decision 13:03 (HQ decides; recommendation below)
ACCEPT 4 into context/STATS-NOEMA.csv (NOT Context STATS.csv — that file is the context-loop count only): FIX-8, FIX-9, FIX689-REBASE, N-CTX-1-1 (points adopted r-018). FIX-6 recorded effective=no (passed Ravi review, then Hadi reverted cc698c6 — the leaf/key booklet broke continuity). REJECT 10: N-AUDIT-RAVI0 (41 items, 21 wrong, 49% — not effective; and 09:38 audit predates Hadi's 10:59 revert), N-VERIFY-RAVI0 (unreviewed self-claim on stale RAVI-ZERO base), N-TAKES-B011-031 + N-INTEGRATE-RAVI0 (RAVI-ZERO, r-013 rejected stale — pre-P051 base, live already plays Ravi B011–B031), N-PULSES, N-LABELS-CHIPS, N-CAPTIONS, N-V5-STRICT (r-013 stale / player not Noema's), N-CTX-1-2 (blocked 11:55, mirror absent — since landed r-019, can be re-run, not back-counted). Future Noema jobs: row ids N-100+ in CTX_JOBLIST (FIX-8=N-100, FIX-9=N-101, FIX689-REBASE=N-102, N-CTX-1-1=N-103, FIX-6=N-104); one STATS-NOEMA.csv row per job, real start/end, no minutes='?'.
