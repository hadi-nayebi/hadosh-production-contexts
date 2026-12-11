# TRIAGE-1815 — pending context queue cut to score_beat gaps (2026-12-11 18:15–18:25 EST)

Script: `context/triage/triage_1815.py` (dry run default, `--apply` writes). Raw: `context/triage/TRIAGE_1815.json`.
Rule: a pending job is kept only if its family fills a `completeness.py score_beat()` row that is missing for its beat,
and no running / claimed / done-unreviewed job (or an earlier kept job) already covers that beat+row. Fastest family first
(W before CODE for ChatGPT rows, H before DOC for Hadi rows). Everything else -> `status: deferred` + `deferred_reason:` in
front matter. Bodies untouched. Nothing skipped or deleted. Untouched: Noema-owned rows (4), Learning lane STD/STD-T (51, own lease).

## Result
| | jobs |
|---|---|
| pending before | 1,944 |
| **kept pending** | **758** (incl. 30 REVIEW + 3 TOOLS) |
| deferred | 1,131 |
| untouched (Noema 4 + Learning 51) | 55 |
| pending after (jobstats) | 813 |

Deferred by reason: second passes W2/H2/S2/A2/N2 542 · old 9-pass families R/A/N 299 · S story pass 124 (comes after plan-ready) ·
duplicates (row already met / in flight / taken) 117 · RES verify-only 44 · pilot kinds TXT/CAM/MAT/TRN/AQ 5.

Kept by family: ASSET 122 · HAND 121 · C 110 · CLK 109 · W 77 · AUD 49 · P 38 · L 35 · REVIEW 30 · H 25 · STYLE 21 · RES 10 · DOC 4 · TOOLS 3 · CODE 3 · CPT 1.

Missing rows across 124 beats (before triage): audio 123 · assets 122 · handoff 122 · clock 115 · cut 110 · style 110 · hadi 98 · chatgpt 90 · concepts 84 · frames 39 · live 35.

## Per ARC step (v2 draft numbering; steps 17, 19, 21, 22 have no beat files yet)
| ARC | beats | kept jobs | job-min | beats with a gap no job covers | beats plan-ready if all kept land |
|---|---|---|---|---|---|
| 1 | 8 | 76 | 176 | 0 | 8 |
| 2 | 12 | 110 | 243 | 0 | 12 |
| 3 | 15 | 123 | 273 | 0 | 15 |
| 4 | 13 | 68 | 139 | 6 (B040–B045 clock; B040 frames+style) | 7 |
| 5 | 3 | 14 | 30 | 0 | 3 |
| 6 | 3 | 15 | 32 | 0 | 3 |
| 7 | 1 | 5 | 10 | 0 | 1 |
| 8 | 9 | 49 | 103 | 0 | 9 |
| 9 | 12 | 60 | 128 | 8 (audio B071–B078) | 4 |
| 10 | 9 | 43 | 95 | 4 (audio B079a–B081) | 5 |
| 11 | 1 | 6 | 12 | 0 | 1 |
| 12 | 17 | 80 | 176 | 0 | 17 |
| 13 | 4 | 21 | 44 | 0 | 4 |
| 14 | 6 | 31 | 65 | 0 | 6 |
| 15 | 6 | 30 | 63 | 0 | 6 |
| 16 | 3 | 17 | 35 | 2 (audio B106–B107) | 1 |
| 18 | 1 | 5 | 10 | 1 (audio B108) | 0 |
| 20 | 1 | 5 | 10 | 1 (audio B109) | 0 |

**102 of 124 beats** reach all-rows-met if every kept job lands; 22 need 24 new jobs (16 AUD, 6 CLK, 1 P, 1 STYLE).
Concepts: 84 beats miss C### ids but only one ALL-range CPT job is pending -> needs per-collection CPT jobs (not created).

## Hours
- Job time: 1,644 worker-minutes (measured family medians) / 6 workers = **4.6 h**; at 79% effective (rework of the rest) = **5.8 h**.
- Reviews: one ~1.8 min review per job = ~3.8 h more on the same 6 workers -> **~9.6 h total** if the dispatcher keeps 6 busy.
- At the throughput actually measured this afternoon (~20 jobs/h, dispatcher cron timing out) the same 758 jobs take **~38 h**. The dispatcher is the bottleneck, not the list.
- Order: C (cut events, 110 × 3.4 min) gates HAND/AUD/ASSET (they need C on both beats) -> run C + CLK + W first.

## First to plan-ready (fewest job-minutes per beat, no uncovered gap)
ARC-7 boatness (1 beat, 5 jobs, ~10 min) · ARC-11 back to 13 (1 beat, 6 jobs) · ARC-5 computer local space (3 beats, 14 jobs) · ARC-6 fan + 4th dimension (3 beats, 15 jobs) · ARC-13 clusters (4 beats, 21 jobs).
For the live-film parity work, ARC-4 (B036–B048) has 7 beats completable; B040–B045 need CLK jobs created.

## Tools
`deferred` is its own bucket: jobstats status count (not pending, not done; excluded from owner count), jobviews WORD + body-note regex, jobcommit normalize regex. Dispatcher only picks `pending`, so deferred rows are never dispatched. To revive: set `status: pending` and drop `deferred_reason`.
