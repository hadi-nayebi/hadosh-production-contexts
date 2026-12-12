---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 3
job: B041-B042-RULING-QUEUE
updated: "2026-12-11 23:35 EST"
---
# B041–B042 ruling queue for Ravi

## Ravi rulings — 7 questions

1. B1 (B041 r1 + B042 r1): Is cut-time hand-off sufficient, or must film_t0/film_range be measured/filled? — A) cut-time sufficient, delete gaps[0] (B041) / gaps[0]+gaps[1] (B042) with reason; B) require measured film_t0/offset and fill film_range.
2. B3 (B041 r4): Are pair rings out of B041, closing OPEN-2 as not-applicable? — A) rings out, no code-t→cut-t map for B041; B) require measured map.
3. B4 (B041 r3-remainder): What do pair 'Beats 40-41' map to in our ids? — A) Ravi maps them; B) rule out-of-scope for B041.
4. B5 (B042 r6): Is a houseboat chip/tag asset required, or tag colour-change only? — A) chip required, create/name asset, port cross-fades it; B) no chip (no-dup-names), close conflicts[0] with reason.
5. B6 (B041 r6 + B042 r11): Are CONCEPTS C### ids required for B041/B042 plan_ready? — A) assign CPT B041–B045 run + CONCEPTS.md ledger to named owner as own job; B) rule not required, record reason.
6. B7 (B042 r9): Does similarity argument span B041–B045, or close at B042? — A) spans B041–B045, B043–B045 carry thread; B) pair picture B041+B042 only, closes at B042.
7. B11-part (B041 r7 remainder): Were visual[0]/[1] and story[1] times derived from the wrong clock? — A) shift +3.36 s only values proven wrong-clock-derived; B) strike to `time TBD — re-measure on cut clock`.

## Measurements / listens — 4 grouped items (B2, B8, B9, B10) + B11 remainder checks

- **B2 B042 r8 (anchor):** Which anchor matches measured "Look" onset: 271.54 or 271.833? Matching anchor wins; neither = measured t0 is new anchor; do not average. 0.1 s grabs + waveform onset measurement only; per stage-2315 measure, primary timing files cannot decide this (verify §4: both target lines 0 hits). Unblocks re-anchoring rows 1/7/10/13 and placing A4 ring windows.
- **B8 B041 r9 + B042 r13-listen:** Are `flower/39-search.wav` (B041) and placeholder `B042_ravi.wav` (B042) Ravi-only, exact line, placeable? PASS only Ravi-only zero other voice + exact words; FAIL/uncertain = name/generate replacement Ravi clip (never 39-pair.wav for B041). Full listen by reviewer ≠ owner: identity, exact words, duration, onset/offset, hash/format; B042 duration vs speech 2.0/dur 2.8 and placement from B2 anchor. Unblocks builds.
- **B9 B042 r2+3, r4, r5, r12c:** Dim/green onsets? B040 thumbnail exit? Rings visible at 720p? 13 vessels or 14 cream tags? Record measured values; ring FAIL recorded, fix needs separate Ravi ruling with grabs. One 0.1 s grab set 271.5–274.1 at 720p decides all four (±0.1 s; tag count in pre-dim 271.5 grab + `flower/vessels.json` pins). Unblocks A4 onsets/count.
- **B10 B041 r2 + r8:** When do photo thumbnails fade/disappear after 270.16? Are the 5 raw C-pass bullets confirmed/corrected/rejected? Ravi marks each bullet CONFIRMED / CORRECTED (with text) / REJECTED. 0.1 s grabs from 270.16 through B042 until absent decide thumbnail exit (cross-write B9 r4); Ravi review decides bullets. Unblocks A3 exit key.
- **B11 remainders (non-ruling part):** B041 r10 / B042 r7: exact shared paths + render/commit state? List actual paths, replace unnamed "map prims". Reviewer checks each shifted value against cut grabs; existence-check of timeline/port/vessels/prims and rendered frames vs cut.

## Unconditional edits — count 5 (titles only)

- A1 — B041 row 3-partial
- A2 — B041 row 7 (cut_range only)
- A5 — B042 row 12a
- A6 — B042 row 12b
- A7 — B042 row 13-exclusion

## Internal inconsistency

§1a claims "Exact old→new copied verbatim" for the 5 unconditional edits, but A5 and A7 in that same list are flagged MISSING-OLD-TEXT with no verbatim old text given.

Counts: Ravi rulings 7; measurements/listens 4 grouped items (B2, B8, B9, B10) + B11 remainder checks; unconditional edits 5; plan_ready no; verified 0; gaps_closed 0; duplicates 3.
