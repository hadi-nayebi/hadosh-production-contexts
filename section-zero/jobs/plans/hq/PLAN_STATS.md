# PLAN_STATS.md: measured durations behind the multi-day plan
Built 2026-12-14 ~18:05 EST by a planning worker (script /tmp/planstats.py, output /tmp/planstats.json, both ephemeral; re-run the method below to refresh).
Minutes everywhere. "med" is the median and "p25–p75" the middle half. n is the sample size. Read the caveats before quoting any number.

## Method and sources
- **Row "minted" time** = first appearance of `jobs/ctx/<row>.md` in a pusher ledger file `plans/jobs/ledger/<YYYYMMDD-HHMMSS>.json` (filename stamp is NY time). There are 1,414 ledger files. 6,506 of 7,437 rows have a first-seen time. This is the time the row landed, not the time it was written, so it can run late by up to a push cycle (~3 min).
- **Row "done" time** = front-matter `updated:` on rows whose status starts with `done`. This is the LAST update, so a later review or flip can push it later. Done times are an upper bound.
- **Review time** = the first timestamp inside `reviewed_by:`, or `review_claimed_at:` when there is none. Only rows that carry one are counted.
- Values above 72 h and below 0 are dropped as clock or flip artefacts.
- **Flow by hour of day** = `hidden_files/strategy/HISTORY.jsonl` (115 snapshots, 2026-12-13 22:27 → 2026-12-14 17:45). That covers only ~19 h, so each hour of day has 1 day of data.
- **Unit PDF timeline** = file mtimes of `plans/context/units/unit-NN/unit-NN-storyboard-v*.pdf` (shown in UTC by ls, converted to EST here), plus approval times from each `APPROVED.md`.

## 1. Job types: minted → done (cycle) and done → reviewed (review lag)
| family | n done | cycle med | cycle p25–p75 | review lag med (n) | effective yes/no among verdicted |
|---|---|---|---|---|---|
| GAPCLOSE (context gap line) | 837 | 27 | 14–52 | 0 (22) | 34 / 6 |
| UPDF (unit PDF piece) | 335 | 103 | 53–225 | 0 (77) | 123 / 11 |
| LAYER (film layer, mostly Noema) | 261 | 1235 | 713–3303 | 0 (40) | 85+12 partial / 3 |
| SKEL (audio skeleton) | 166 | 86 | 7–221 | n/a | 3 / 1 |
| RECIPE | 111 | 29 | 16–41 | n/a | 6 / 1 |
| ASSET | 110 | 546 | 229–680 | n/a | 15 / 0 |
| TX (transcript) | 126 | 404 | 159–945 | n/a | 7 / 3 |
| ATOM (atomic build) | 72 | 201 | 15–2828 | 10 (5) | 20 / 2 |
| EXEC (Noema Execute) | 26 | 78 | 35–95 | n/a | 7 / 1 |
| REF (reference agree) | 56 | 64 | 21–134 | 10 (3) | 15 / 3 |
| VERIFY | 23 | 66 | 53–755 | n/a | 5 / 2 |
| GATE (code gates) | 52 | 33 | 23–54 | 3 (12) | 29 / 3 |
| FIX | 133 | 40 | 16–209 | 0 (10) | 19 / 3 |
| AUD (audio) | 78 | 2492 | 19–2704 | 12 (4) | 12 / 0 |
| CTXREV | 133 | 20 | 7–186 | 16 (8) | 11 / 0 |
| TLDR rows | 97 | 24 | 8–65 | 0 (9) | 12 / 1 |

By lane (cycle med, p25–p75): context 106 (56–433) · dispatcher 81 (28–2730) · learning 51 (32–151) · reviews 98 (71–173) · teamwork 36 (17–75) · main 71 (24–208) · **noema 2941 (1360–3315)**.

What this means:
- Small context work (GAPCLOSE, RECIPE, GATE, FIX) finishes in **under an hour**.
- A unit-PDF piece takes **~1.5–4 h**, and assets **~4–11 h**.
- Noema-lane rows take **~2 days** from mint to done. Most of that is queue wait, not work: EXEC rows, when actually run, take a median of 78 min. **The Noema queue is the slowest stage in the system.**
- Review lag is a median of **0 min** where a review exists, because most reviews happen in the same pass. That covers only verdicted rows, though: most done rows carry no verdict (the "-" column in /tmp/planstats.json). The share of done rows with a review is therefore low and is NOT a measure of review speed.

## 2. Flow by hour of day (HISTORY.jsonl, finished/h · reviewed/h · backlog, mean of snapshots)
| EST hour | finished/h | reviewed/h | backlog |
|---|---|---|---|
| 22–23 (12-13) | 138–147 | 37–84 | 118–162 (surge) |
| 00–03 | 86–123 | 51–81 | 27–42 |
| 04–06 | 68–81 | 57–70 | 5–18 |
| 07–11 | 49–80 | 43–72 | 6–17 |
| 12–15 | 46–65 | 38–52 | 5–13 |
| 16–17 | 27–36 | 26–27 | 1–9 |
- Night (22:00–06:00) throughput was **2–3× the afternoon**. The afternoon of 12-14 (14:00–18:00) was the slowest stretch measured, at 27–50 finished/h, with high machine load (load ratio 3–6).
- **Caveat:** this is one day per hour slot, so it can't separate time of day from what happened that day (the surge night, then the comms spiral this afternoon).
- Row done-times by hour (last `updated`, ~4 days) show the same shape: 22:00–01:00 at 258–380 rows/h-slot against 122–175 in 13:00–21:00.

## 3. Unit PDF timeline (v1 → Hadi 100%)
| unit | v1 built (EST) | approved (EST) | wall clock | versions |
|---|---|---|---|---|
| U2 | 12-12 19:34 | 12-13 21:48 | ~26 h | 5 |
| U3 | 12-12 21:41 | 12-13 21:27 | ~24 h | 5 |
| U4 | 12-12 22:22 | 12-14 03:44 | ~29 h | 7 |
| U5 | 12-13 01:40 (v2; v1 file absent) | 12-14 06:05 | ≥28 h | 7 + 5 sub-versions |
| U6 | 12-13 03:00 | not yet (v4 Hadi 75 at 14:26, v5 built 17:44) | 39 h so far | 5 |
| U7 | 12-13 03:28 | paused behind U6 | n/a | 5 |
- **Median v1 → approval: ~27 h, 5–7 versions, ~4–5 h per version** (n=4).
- The fastest stretch was U4 v6 → v7 → approval: 02:34 → 04:21 (UTC mtimes) and approved 03:44 EST. The last-1% step can take **≤2 h** when Hadi is up.
- Units were built **in parallel**. U2–U5 were all in progress at once, and U2 and U3 were approved 21 min apart. Story-order approval (Hadi 14:15) still lets the next unit mature to 80 while the current one waits.
- Approvals land in **evening and night**: 21:27, 21:48, 03:44 and 06:05. Today's rulings came 12:56–17:59.
- **Caveats:** mtimes can be rewritten (U5 v7's mtime is after its approval, from a cover rebuild). U1 history is absent (only the APPROVED v9 file is present).

## 4. Hadi response latency
- **NOT MEASURED.** The message-history query by hour timed out on the db tool (statement timeout).
- Proxy: approvals cluster 21:00–06:00, and rulings and feedback 12:00–18:00. Re-run against the chat transcript before relying on exact windows.

## 5. Gaps not measured (label, don't guess)
- Staging → live promotion time. There have been too few promotions, and the ledger stage-* files don't record live pushes.
- Element-layer build time. No element layer has been built yet. Background (void) layer time is also unknown: rows 20555/20595 are not landed.
- True work time vs queue time per row. Rows don't record a claimed-at time consistently (`review_claimed_at` exists only for reviews).
- Noema's own numbers. Her answer to r-642 was not in inbox_noema when this was written.

## 6. Context-family atomic jobs by category (row 66804, 2026-12-14 23:56 EST)
Proposal input for the F0 plan thread only; no plan implemented. Categories named for the catalog: **PDF panel, desc, REF, gapclose**.
Method: done rows (`status` starts `done`) in `plans/jobs/ctx/*.md`. "Own" = explicit claim stamp (front-matter `claimed_at`, or a body line starting `claimed`/`claim` with a full date) → front-matter `updated`, 0–720 min kept. "Cycle" = first ledger appearance of the row file (`plans/jobs/ledger/*.json` filename stamp, NY) → `updated`, 0–4320 min kept; cycle includes queue wait, so it is an upper bound, not own execution. p90 = nearest-rank. Minutes.

| category (definition) | rows / done | own claim→updated med / p90 (n) | cycle ledger→updated med / p90 (n) | source rows |
|---|---|---|---|---|
| PDF panel (id contains `PANEL`, or family `UPDF-PANELS`) | 10 / 4 | 206 / 377 (2) | 513 / 1159 (4) | own 10081, 12750; cycle 9448, 10081, 23963, 12750 |
| PDF panel proxy: all `UPDF*` family (panel work mostly lives inside these) | — / 358 | 22 / 136 (17) | 94 / 725 (315) | cycle e.g. 6997, 6998, 7091, 7078, 7167, 7169–7173 |
| desc (id contains `DESC`, or family `DESC`/`UPDF-DESC`) | 20 / 19 | not measured (0) | 23 / 325 (11) | cycle 6998, 9511, 9431, 9651, 9565, 65823, 65863, 65903, 65943, 65983, 66023 |
| REF (family `REF`, or id starts `REF-`) | 64 / 62 | 9 / 9 (1) | 62 / 173 (49) | own 50574; cycle e.g. 12978, 13008, 13018, 13033, 13048, 13058 |
| gapclose (family `GAPCLOSE`, or id starts `GAPCLOSE`) | 906 / 864 | 9 / 38 (6) | 30 / 210 (554) | own 6291, 6293, 6296, 6875, 10082, 10174; cycle e.g. 5657–5669 |

What this means for the catalog:
- **Own execution is barely recorded.** Only 9 rows in the whole job system carry front-matter `claimed_at`; explicit body claim stamps give n=2/0/1/6 in the four categories. Claim→updated also includes any wait after claiming, so even those are upper bounds. No category except gapclose can be honestly sized at ≤10 min own work from stamps alone.
- **gapclose** is the one measured atomic type: own med 9 min (n=6), cycle med 30 min (n=554). It fits a ≤10-min type at the median; p90 (38 own / 210 cycle) is queue and outliers, not the type's size.
- **PDF panel** literal rows were composite jobs (own med 206 min, n=2), not atomic panel jobs; the UPDF proxy (own med 22, cycle med 94) mixes whole-PDF pieces. A ≤10-min panel type (one panel image, one panel fix) is a new, smaller type with no measured history yet — size it by splitting, then measure.
- **desc** cycle med 23 min (n=11, p90 325) and **REF** cycle med 62 min (n=49, p90 173) are queue-inclusive; their own-work size is unmeasured (desc n=0, REF n=1 at 9 min).
- Catalog consequence: every new job type should stamp `claimed_at` at claim and flip `updated` at done, or the next plan round will again have cycle times instead of own-execution times.
