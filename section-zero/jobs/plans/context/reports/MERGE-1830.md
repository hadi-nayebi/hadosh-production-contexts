# MERGE-1830 — where the context markdown lives, and the merge (2026-12-11 18:30–18:40 EST)

## Layout (answer to Hadi 18:28)
- ONE branch for all context: GitHub `muse/sz-jobs`, folder `section-zero/jobs/plans/` (local mirror `~/workspace/section-zero/polish/plans/`).
  - Beat context: `context/<BEAT>.md` — one file per beat (131 files incl. 6 ALT forks), every family (W, H, C, CODE, DOC, S, STD…) appends into the SAME beat file.
  - Jobs: `jobs/ctx/<row>.md` — one file per job (front matter = state), ~2,390 files.
  - Playbooks/briefs/knowledge/HQ: `playbooks/`, `context/WORKER_BRIEF.md`, `knowledge/`, `hq/HQ.json`.
- Not merged before this job: Noema's findings (her job docs sit on her own machine; only her Drive HQ messages reached us — 0 of 131 beat files cited her).

## 1. Noema fold
- Source: Noema Drive HQ n-033…n-098 (pulled 18:30 EST). n-005…n-032 skipped = morning build packages (RAVI-ZERO v1–v5, FIX-6/8/9), integrated or rejected by 10:44, not context.
- 103 beat files got one `## NOEMA (raw, unreviewed …)` section: 241 finding bullets added, 4 marked DUP, 354 job-row pointers (N-id, family, items, gaps_closed, authority_read).
- STATS-NOEMA.csv: 123 → 528 rows (+405 N-rows N-105…N-677, dedup by id). 50 ids in that range never posted as valid 19-column rows (e.g. N-189, N-500).
- LIMIT: her HQ messages carry summaries only (~3 claims per job live in her local JOB-*.md docs). Per-claim detail for ~500 jobs is NOT here until she uploads those docs.
- Beats she names with no beat file (orphans, no file created): B069/B070 (phantom zero-length), B090/B091/B098 (retired), B100/B101/B103/B104 (cut), B110/B111 (do not exist).
- Wide-range findings (>12 beats) not copied into beat files, kept here:
  - n-046/n-071/n-073/n-079: Ravi-only hazard — Hadi-reference voice recipes / non-strict defaults across B009–B020 (voice-11 definitively Hadi clone, N-500).
  - n-065: clocks −6.547 s / +10.490 s systematic; Ravi-only fallback hazard B011–B031 + advertised Hadi variants B050–B107.
  - n-049: ARC tags B021–B068 0 orphans; 13-arrow OPEN B060/B061 (14), B066/B067 (12).
  - n-064/n-080: Ravi-only B049–B111 strict 1/63, hard-FAIL 2/63; picture-empty fragments B049–B111.
  - n-078: CODE coverage 111/111 B001–B111; live fragments B036–B048 + ARC v1.2/ENDING_MAP absent on her host; Ravi-only census B001–B048 strict-provable 2/48.
  - n-088/n-091: primaries absent B038–B048 and B087–B111 (computer/ ends Beat 76; comment/grounded/five/continuity/overlay/review/flower/workshop not synced).
  - n-070: coverage B001–B019 missing 14/19 (her count).

## 2. sz-plans fold
- `muse/sz-plans` writer = the Learning loop (cron `sz-learning-loop`, commits "learning-HHMM", author Muse (Ravi)); it pushes to sz-plans under `section-zero/muse-polish/plans/` AND its edits reach sz-jobs via the sync. Last sz-plans commit dec7a59 17:54 EST.
- Compared 266 files: 73 identical, 10 differ (all newer on sz-jobs; learning content e.g. ATTENTION Load lines present on sz-jobs), 183 only on sz-plans → 116 exist on sz-jobs's old layout (`section-zero/jobs/jobs|observe|…`), 40 exist locally, 27 truly orphaned (pre-08:16 EST job leftovers + PNGs).
- Folded into `plans/archive/sz-plans/` (text only): jobs/pending/P143.md, plan/p057/* (7 files), J0099 sz_job.diff, J0060 review.py.diff, J0035 proof.out, J0059 test_render_slot.log, and the master TIMINGS log (`section-zero/muse-polish/TIMINGS.md`, 1,233 lines — the Learning loop writes it to sz-plans only; sz-jobs had just a 23-line plans/TIMINGS.md). Binary orphans (ending option PNGs, J0073/J0075 sheets) left on sz-plans.
- Fix for HQ: point the Learning loop at sz-jobs only (`jobcommit.py` / syncdiff) and stop its sz-plans pushes; TIMINGS.md should live in plans/.

## 3. Old branches
- `muse/sz-context` (adccdd0, 12:01 EST): 87 CTX commits that wrote `context` blocks into scene fragment JSON (pre-12:00 design). Checked all 85 beats' context strings against plans/context/<BEAT>.md|.json: 100% present (migrated). Nothing missing.
- `muse/sz-noema-b046-050` / `-b051-055` / `-earlier-b031-035` (05:24 EST): rough builds from before the 09:02 reset. Unique text folded to `plans/archive/noema-branches/` (P071-job.md — differs from sz-jobs J0138 copy; build_p072.py — absent on sz-jobs). Video work NOT merged anywhere: the b031-035 pulse retime there ("add B035 speedboat pulse", drop kayak pulse) is not in live b031-035 — a Ravi decision, not a merge.

## Commit status
- BLOCKED: GitHub core API for the token is exhausted (5000/5000, reset 18:47:47 EST). jobcommit "tree failed 403" ×2 at 18:33–18:34. All local; nothing committed under MERGE-1830 yet.
