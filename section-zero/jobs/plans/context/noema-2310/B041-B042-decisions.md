---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B041-B042-DECISIONS
updated: "2026-12-11 23:10 EST"
---
# B041–B042 decisions for Ravi (blocking-first; from stage-2305 fixpackets only)

Apply-ready edits skipped: 7 (B041 rows 3-partial, 7, 10; B042 rows 7, 12a, 12b, 13-exclusion).

## Rulings
- B041 row 1 | Is cut-time hand-off sufficient, or must film_t0 be measured? | A) cut-time sufficient, delete gaps[0] with reason; B) require measured film_t0/offset | Recommend B unless integrator confirms A in writing | Unblocks B041 hand-off build (row 5).
- B042 row 8 | Which anchor matches measured "Look" onset: 271.54 or 271.833? | MEASURE (0.1 s grabs + waveform): matching anchor wins; neither = measured t0 is new anchor, do not average | Recommend measure, no pre-pick | Unblocks re-anchoring all beat-local timings, rows 1/7/10/13.
- B042 row 1 | Fill film_range/film_t0 from measurement, or rule both unneeded? | A) fill from measured film placement; B) rule unneeded, delete gaps[0]/gaps[1] with reason | Recommend A unless integrator confirms cut-time alone suffices | Unblocks B042 hand-off build (row 10).
- B041 row 4 | Are pair rings out of B041, closing OPEN-2 as not-applicable? | A) rings out, no code-t→cut-t map for B041; B) require measured map | Recommend A (only option trio evidence supports) | Unblocks B041 hand-off build (row 5).
- B042 row 6 | Is a houseboat chip/tag asset required, or tag colour-change only? | A) chip required, create/name asset, port cross-fades it; B) no chip (no-dup-names), close conflicts[0] with reason | Recommend A if cut-is-floor governs; B only if Ravi confirms no-dup-names overrides | Unblocks port edit (row 7) and build (row 10); build neither until ruled.
- B041 row 3 | What do pair 'Beats 40-41' map to in our ids? | A) Ravi maps them; B) rule out-of-scope for B041 | Recommend A (no basis for B in sources) | Unblocks closing open_questions[2] remainder.
- B041 row 6 + B042 row 11 | Are CONCEPTS C### ids required for B041/B042 plan_ready? | A) assign CPT B041–B045 run + CONCEPTS.md ledger to named owner as own job; B) rule not required, record reason | Recommend one ruling for both beats; packet cannot pick (sources silent) | Unblocks plan_ready path for both beats.
- B042 row 9 | Does similarity argument span B041–B045, or close at B042? | A) spans B041–B045, B043–B045 carry thread; B) pair picture B041+B042 only, closes at B042 | Recommend A (only Hadi-direction evidence in sources) | Unblocks B043–B045 context scope; record in B041+B042 context.

## Measurements / review (reviewer ≠ owner where stated)
- B041 row 9 | Is flower/39-search.wav Ravi-only, exact line, placeable 267.66–270.24? | LISTEN in full: identity, exact words, duration, onset/offset, hash/format; PASS only Ravi-only zero other voice; FAIL/uncertain = name replacement Ravi clip, never 39-pair.wav | Recommend listen before any build | Unblocks B041 build (row 5).
- B042 row 13 | Is placeholder B042_ravi.wav Ravi-only, exact line, duration reconciled? | LISTEN in full: identity, words "Look at the houseboat and the cutter.", duration vs speech 2.0/dur 2.8, placement from row-8 anchor; FAIL/uncertain = generate/name final Ravi clip | Recommend listen; placeholder alone is not a pass | Unblocks B042 build (row 10).
- B042 rows 2+3 | What are dim onset and green houseboat/cutter onset times? | MEASURE 0.1 s cut grabs 271.5–274.1, each ±0.1 s (expected windows only: green ≈272.2–272.25 or ≈272.48–272.54 by anchor) | Recommend one C-pass grab set | Unblocks port onsets (row 7); same grabs serve rows 4, 5, 8, 12c.
- B041 row 2 | When do photo thumbnails fade and disappear after 270.16? | MEASURE 0.1 s grabs from 270.16 through B042 until absent: last opaque, first fading, first absent | Recommend measure; 270.16–270.24 currently extrapolated, not measured | Unblocks still-hold exit key (row 10 spec).
- B042 row 4 | When do bottom-left B040 thumbnails exit? | MEASURE in same grabs: last fully-visible, first fading, first absent (present at 271.5); cross-write into B041 row 2 | Recommend same grab set as rows 2+3 | Unblocks open_questions[2] and B041 thumbnail timing.
- B042 row 5 | Are houseboat and cutter rings visible at 720p, and when? | MEASURE from row-2/3 grabs at 720p per ring: visible yes/no + first/last visible t; not visible = recorded FAIL, fix needs Ravi ruling with grabs | Recommend measure before ruling any fix | Unblocks ring fix decision if FAIL.
- B042 row 12c | Is the true count 13 vessels or 14 cream tags? | MEASURE count cream tags in pre-dim grab (271.5) and pins in flower/vessels.json; edit losing text to measured count | Recommend count, do not guess | Unblocks settled tag count for port (row 7).
- B041 row 8 | Are the 5 raw C-pass bullets confirmed, corrected, or rejected? | Ravi marks each CONFIRMED / CORRECTED (with text) / REJECTED in shared context | Recommend Ravi review; no noema edit substitutes | Unblocks non-provisional still-hold reliance.

Counts: rulings 8 rows in 7 lines (B041 rows 1, 3, 4, 6; B042 rows 1, 6, 9, 11; B041-6/B042-11 combined); measurements/review 10 rows in 9 lines (B041 rows 2, 8, 9; B042 rows 2, 3, 4, 5, 8, 12c, 13; B042-2+3 combined, B042-8 listed second as blocking anchor); apply-ready skipped 7. Blocked hand-off builds B041 row 5 / B042 row 10 excluded (no decision until above resolve). plan_ready no; verified 0; gaps_closed 0.
