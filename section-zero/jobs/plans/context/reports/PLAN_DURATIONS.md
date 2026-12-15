# PLAN_DURATIONS — measured job durations by family (proposal input only)

- Row: 66924 PLAN-DUR-MEASURE-2342 · Snapshot: 2026-12-15 00:05 EST · **Expiry: 2026-12-16 00:05 EST** (24 h) or when the job-type catalog is adopted, whichever first. Per L-879: re-measure fresh before citing after expiry; never cite this snapshot as current past expiry.
- Purpose: F0 planning input for sizing multi-day blocks (Hadi 2026-12-14 23:35/23:51: plan = <100 job types, each instance ≤10 min, unit PDF ≈1 h). Proposal input only — implements nothing.

## Method

- Source: front matter of `plans/jobs/ctx/*.md` at snapshot (7693 rows). Finished = status `done` or `done-unreviewed` (5302 rows).
- Duration = `review.minutes` (recorded start→end execution window in the review block; same source as `jobgrowth.family_expected_min`). Present and >0 on 2124 of 5302 finished rows (40% coverage); placeholder 0-minute blocks excluded.
- Median and p90 (90th percentile, linear interpolation) in minutes; n = rows with minutes; finished = all finished rows in family (coverage denominator).
- Caveats: (1) only reviewed rows carry minutes — unreviewed families/types are under-represented, so n/finished is part of the reading; (2) minutes are worker/reviewer-recorded, rounded, own execution only — queue wait, review time, rework/redo rows and parent wait are NOT included (Hadi 2026-12-14 18:56: a parent's size is its tree, children's time never counted in the parent); (3) these are past-system durations (the old waste Hadi rejected 23:51), a sizing floor/reference, never the target; (4) families here are historical row families, not the <100 planned job types — mapping types→families is a planning decision this table only feeds.

## Overall: median 3.0 min · p90 7.0 min · n=2124 of 5302 finished · max 100 min · 68 rows (3.2%) over the 10-min atomic cap

## By family (n ≥ 3, sorted by n)

| family | median min | p90 min | n | finished | coverage |
|---|---:|---:|---:|---:|---:|
| GAPCLOSE | 4.0 | 9.0 | 164 | 839 | 20% |
| TX | 1.0 | 4.0 | 101 | 129 | 78% |
| CLK | 3.0 | 6.0 | 73 | 121 | 60% |
| W | 3.0 | 10.0 | 73 | 125 | 58% |
| HAND | 3.0 | 7.0 | 72 | 88 | 82% |
| STD | 2.0 | 5.0 | 68 | 196 | 35% |
| ASSET | 2.0 | 5.4 | 67 | 110 | 61% |
| C | 3.0 | 7.0 | 62 | 110 | 56% |
| FIX | 3.0 | 9.0 | 60 | 147 | 41% |
| TLDR | 3.0 | 8.3 | 58 | 106 | 55% |
| UPDF-APPLY | 3.0 | 7.0 | 58 | 87 | 67% |
| REVIEW-N | 1.0 | 3.0 | 57 | 57 | 100% |
| RECIPE-hadi | 1.0 | 2.0 | 54 | 70 | 77% |
| AUD | 3.0 | 6.0 | 52 | 78 | 67% |
| UPDF | 3.0 | 6.6 | 45 | 78 | 58% |
| SKEL | 2.0 | 4.0 | 42 | 80 | 52% |
| REF | 3.0 | 7.0 | 41 | 60 | 68% |
| REVIEW | 4.0 | 9.0 | 41 | 610 | 7% |
| ESC | 3.0 | 6.0 | 38 | 124 | 31% |
| TOOLS | 3.0 | 7.8 | 37 | 78 | 47% |
| H | 2.0 | 3.5 | 33 | 37 | 89% |
| GATE | 3.0 | 5.6 | 28 | 69 | 41% |
| AUDIO | 3.0 | 6.0 | 26 | 39 | 67% |
| CONVERGE | 3.0 | 6.0 | 25 | 124 | 20% |
| UPDF-VERIFY | 5.0 | 12.0 | 25 | 60 | 42% |
| CTXREV | 3.0 | 7.4 | 24 | 145 | 17% |
| LAYER-camera | 3.5 | 5.0 | 24 | 48 | 50% |
| MANIFESTO | 5.0 | 9.0 | 24 | 51 | 47% |
| P | 3.0 | 8.0 | 24 | 25 | 96% |
| CODE | 2.0 | 9.6 | 22 | 41 | 54% |
| CPT | 2.0 | 3.9 | 22 | 29 | 76% |
| LAYER | 3.0 | 4.0 | 22 | 30 | 73% |
| LAYER-space | 4.0 | 7.9 | 22 | 65 | 34% |
| RECIPE-audio | 1.0 | 2.0 | 22 | 22 | 100% |
| RES | 2.0 | 12.9 | 22 | 29 | 76% |
| SKEL-FIX | 2.0 | 6.0 | 22 | 83 | 27% |
| LAYER-pulses | 4.5 | 10.0 | 20 | 45 | 44% |
| UPDF-ANCHOR | 2.0 | 4.0 | 20 | 71 | 28% |
| ALT | 2.0 | 3.4 | 19 | 57 | 33% |
| ATOM | 3.0 | 7.8 | 19 | 72 | 26% |
| GAP | 2.0 | 5.0 | 18 | 48 | 38% |
| PLAN-ATOM-space | 2.0 | 5.2 | 17 | 22 | 77% |
| LAYER-assets | 5.0 | 7.5 | 16 | 41 | 39% |
| STYLE | 6.0 | 31.0 | 16 | 20 | 80% |
| CTX | 3.5 | 8.4 | 14 | 49 | 29% |
| AUDIT | 2.0 | 5.0 | 13 | 17 | 76% |
| UPDF-CTX | 3.0 | 6.6 | 13 | 37 | 35% |
| DOC | 3.5 | 8.7 | 12 | 17 | 71% |
| S | 3.0 | 9.8 | 12 | 12 | 100% |
| SCHEMA | 3.0 | 7.6 | 12 | 18 | 67% |
| STD-T | 3.0 | 9.0 | 12 | 25 | 48% |
| TOOL | 4.0 | 5.9 | 12 | 18 | 67% |
| ? | 7.0 | 10.0 | 11 | 30 | 37% |
| EXEC-ATOM | 6.0 | 7.0 | 10 | 27 | 37% |
| PLAN-ATOM-camera | 2.5 | 4.3 | 10 | 10 | 100% |
| PLAN-ATOM-text | 2.0 | 3.1 | 10 | 12 | 83% |
| VERIFY-ATOM | 3.0 | 14.0 | 10 | 17 | 59% |
| TEAMWORK | 2.0 | 8.2 | 9 | 42 | 21% |
| LAYER-pace | 5.0 | 7.3 | 8 | 52 | 15% |
| DASH | 2.0 | 6.4 | 7 | 17 | 41% |
| L | 1.9 | 2.8 | 7 | 7 | 100% |
| RECIPE-style | 1.0 | 2.0 | 7 | 13 | 54% |
| VERIFY | 6.0 | 9.0 | 7 | 8 | 88% |
| ADMIN | 2.5 | 4.0 | 6 | 9 | 67% |
| EXECUTE | 2.0 | 4.0 | 6 | 7 | 86% |
| LAYERED | 1.5 | 8.0 | 6 | 6 | 100% |
| RECIPE-chatgpt | 1.0 | 1.5 | 6 | 6 | 100% |
| STAGE | 5.0 | 6.0 | 6 | 6 | 100% |
| UALT | 6.0 | 8.5 | 6 | 6 | 100% |
| UPDF-NARR | 5.0 | 7.5 | 6 | 7 | 86% |
| FILM | 3.0 | 3.0 | 5 | 5 | 100% |
| PLAN | 4.0 | 11.2 | 5 | 21 | 24% |
| ALLOC | 2.5 | 7.2 | 4 | 4 | 100% |
| OBSERVE | 7.0 | 9.0 | 4 | 11 | 36% |
| UNIT | 5.5 | 7.0 | 4 | 10 | 40% |
| UPDF-99 | 7.0 | 9.0 | 4 | 5 | 80% |
| UPDF-MATCH | 3.0 | 3.0 | 4 | 7 | 57% |
| VISUAL | 3.0 | 5.1 | 4 | 17 | 24% |
| PLAN-ATOM-pulse | 1.0 | 1.8 | 3 | 7 | 43% |
| SKEL-U | 6.0 | 6.0 | 3 | 3 | 100% |

## Low-n families (n < 3 — do not size blocks from these alone): 42 families, 51 rows

CTX-GAP (med 2.5, n=2/4), EXEC (med 4.0, n=2/2), G (med 1.1, n=2/2), HQ (med 3.0, n=2/8), LEARN (med 3.0, n=2/39), PROCESS (med 2.0, n=2/9), R-clock (med 2.2, n=2/2), SLOT (med 3.0, n=2/3), UPDF-FIX (med 4.0, n=2/2), ABSENT (med 6.0, n=1/1), APPLY (med 2.0, n=1/1), ARC (med 8.0, n=1/3), CLAIM-GATE (med 6.0, n=1/1), CLK-2 (med 1.0, n=1/1), CLK-ALL (med 2.1, n=1/1), COMMS (med 2.0, n=1/1), CTX-CLK (med 2.0, n=1/1), CTX-CODE (med 2.0, n=1/1), CTX-GAPS (med 2.0, n=1/2), CTX-REVIEW (med 3.0, n=1/2), DISPATCH (med 3.0, n=1/3), DOCS (med 3.0, n=1/2), FIX-MD (med 1.2, n=1/1), G1 (med 1.0, n=1/1), G2 (med 0.9, n=1/2), JSONC (med 5.0, n=1/1), LAND (med 4.0, n=1/1), LAYER-BG (med 3.0, n=1/2), MAIN (med 3.0, n=1/4), PLAN-ATOM-timing (med 2.0, n=1/1), R (med 2.1, n=1/1), RENDER (med 4.0, n=1/1), REVIEW-REDO (med 8.0, n=1/7), SETUP (med 3.0, n=1/2), SHARED (med 9.0, n=1/7), SHAREDPACK (med 2.0, n=1/1), SOURCE_MAP (med 0.9, n=1/1), SYSTEM (med 4.0, n=1/1), UNIT-SW (med 3.0, n=1/2), UPDF-DESC (med 2.0, n=1/1), UPDF-ITER (med 3.0, n=1/1), VERIFY-SKEL (med 5.0, n=1/1)

## Finished families with no minutes at all: 28 families, 41 finished rows

CTX-TOOLS (3), SRCADD (3), SWEEP (3), CHART (2), CTX-REV (2), JSON (2), RELEASE (2), REV (2), VISION (2), XCHK (2), BUILD (1), CENSUS (1), CONDENSE (1), CTXFIX (1), DATA (1), DESC (1), GAPS (1), INFRA (1), LESSONS (1), NOEMA-EFFECT (1), NS (1), PIPE (1), POSITION (1), PROMOTE (1), UNITS (1), UNOTE (1), UPDF-BUILD (1), UPDF-FRAMES (1)

## Reading for the plan

- Most historical families sit at median 1–4 min, p90 ≤10 min: the ≤10-min atomic instance is consistent with measured own-execution for the bulk of row types; the tail (p90 >10 or max ≫10) is where a planned type must be split or explicitly composited.
- Size a block as sum of instance medians for expected load and sum of p90s for the safe bound; add review + queue/refill overhead separately — neither is in these minutes.
- A unit PDF ≈1 h (Hadi 23:51) is a composite of nested atomic types; no single family row here measures it — do not read UPDF-family medians as unit-PDF duration.
