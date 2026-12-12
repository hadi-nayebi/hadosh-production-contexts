---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B041-B042-APPLY
updated: "2026-12-11 23:20 EST"
---
# B041–B042 apply packet (A = apply now, B = blocked)

Sources: `stage-2310/B041-B042-decisions.md`, `stage-2315/B041-B042-measure.md`, and for exact old→new text the rows those files cite in `stage-2305/B041-fixpacket.md` / `stage-2305/B042-fixpacket.md`. No GitHub/Drive calls; nothing here is shared or reviewed yet, so no gap closes on this file alone.

## A. Apply-ready NOW (no ruling, no measurement needed) — 7 edits

1. **B041 row 3-partial** — old `open_questions[2]: … flower 'beat 39' and pair 'Beats 40-41' map to which of our ids?` → new `beat 39 = B041+B042 joined (39-search.wav = B041 take; 39-pair.wav = B042 take, code-clock 5.65 s); pair 'Beats 40-41' mapping UNRESOLVED`. [stage-2305/B041-fixpacket.md row 3]
2. **B041 row 7 (cut_range only)** — old `cut_range [264.3,268.467]` → new `cut_range [267.66,270.24]`. The visual[0]/[1] and story[1] +3.36 s shifts are NOT in A (see B11). [stage-2305/B041-fixpacket.md row 7]
3. **B041 row 10 (spec only)** — in `plans/jobs/B41-J1/timeline.json` + `plans/jobs/BA-B041/port_b041.py`: delete all sweep-pulse/glint/camera-move/fade keys (incl. sweep pulses film 280.42+) and any pair tip-ring keys → replace with single still-hold key: 13-ray flower + opaque thumbnails, cutter present from start, held 267.66–270.24, zero rings. Exit timing and exact shared-path list are NOT in A (see B11). [stage-2305/B041-fixpacket.md row 10]
4. **B042 row 7 (spec constants only)** — in `polish/plans/jobs/BA-B042/port_b042.py`: old `colour flash teal->green on rays + green cutter chip cross-fade; no dim of other rays, no tip rings` → new spec constants: non-pair rays dim to 26%, tags to 30%, houseboat+cutter green, yellow tip rings houseboat 0.55–1.61 s and cutter 1.70–2.76 s beat-local, fixed camera. Onsets, anchor, chip, and tag count are NOT in A (see B2/B5/B11). [stage-2305/B042-fixpacket.md row 7]
5. **B042 row 12a** — append suffix `— TRUNCATED IN SOURCE, DO NOT PLAN FROM; restore from primary source or delete` to each of `story.why_here`, `visual.cut_by_half_second["272.0"]`, `conflicts[0].resolution_needed`. Restoration text is not invented. [stage-2305/B042-fixpacket.md row 12a]
6. **B042 row 12b** — old narration `"start": 291.22` → new `"start": null /* 291.22 struck: unexplained vs cut 271.833; set from row-8 anchor */`. [stage-2305/B042-fixpacket.md row 12b]
7. **B042 row 13-exclusion** — append to context: `EXCLUDED FROM BUILD: flower/39-pair.wav (ChatGPT clone take) — must not reach B042 build/root audio (Ravi-only)`. [stage-2305/B042-fixpacket.md row 13]

## B. Ruling- / measurement-blocked (do not apply) — 11 items

| # | Exact question for Ravi | Options | What measurement decides / unblocks |
|---|---|---|---|
| B1 B041 r1 + B042 r1 | Is cut-time hand-off sufficient, or must film_t0/film_range be measured (B041) / filled (B042)? | A) cut-time sufficient, delete gaps[0] (B041) / gaps[0]+gaps[1] (B042) with reason; B) require measured film_t0/offset and fill film_range | Integrator written confirmation decides A; else film-clock onset measurement. Unblocks hand-off builds B041 r5 / B042 r10. |
| B2 B042 r8 | Which anchor matches measured "Look" onset: 271.54 or 271.833? | Matching anchor wins; neither = measured t0 is new anchor; do not average | 0.1 s grabs + waveform onset measurement only; per stage-2315 measure, primary timing files cannot decide this. Unblocks re-anchoring rows 1/7/10/13. |
| B3 B041 r4 | Are pair rings out of B041, closing OPEN-2 as not-applicable? | A) rings out, no code-t→cut-t map for B041; B) require measured map | No measurement if A (trio evidence); B requires code-t→cut-t map measurement. Unblocks B041 build r5. |
| B4 B041 r3-remainder | What do pair 'Beats 40-41' map to in our ids? | A) Ravi maps them; B) rule out-of-scope for B041 | No measurement; Ravi mapping decides. Unblocks closing open_questions[2] remainder (A1 leaves it UNRESOLVED). |
| B5 B042 r6 | Is a houseboat chip/tag asset required, or tag colour-change only? | A) chip required, create/name asset, port cross-fades it; B) no chip (no-dup-names), close conflicts[0] with reason | No measurement; cut-is-floor vs no-dup-names ruling decides. Build neither until ruled; blocks A4 chip sub-part and build r10. |
| B6 B041 r6 + B042 r11 | Are CONCEPTS C### ids required for B041/B042 plan_ready? | A) assign CPT B041–B045 run + CONCEPTS.md ledger to named owner as own job; B) rule not required, record reason | No measurement; one ruling for both beats. Unblocks plan_ready path. |
| B7 B042 r9 | Does similarity argument span B041–B045, or close at B042? | A) spans B041–B045, B043–B045 carry thread; B) pair picture B041+B042 only, closes at B042 | No measurement; Hadi-direction ruling decides B043–B045 context scope. |
| B8 B041 r9 + B042 r13-listen | Are `flower/39-search.wav` (B041) and placeholder `B042_ravi.wav` (B042) Ravi-only, exact line, placeable? | PASS only Ravi-only zero other voice + exact words; FAIL/uncertain = name/generate replacement Ravi clip (never 39-pair.wav for B041) | Full listen by reviewer ≠ owner: identity, exact words, duration, onset/offset, hash/format; B042 duration vs speech 2.0/dur 2.8 and placement from B2 anchor. Unblocks builds. |
| B9 B042 r2+3, r4, r5, r12c | Dim/green onsets? B040 thumbnail exit? Rings visible at 720p? 13 vessels or 14 cream tags? | Record measured values; ring FAIL recorded, fix needs separate Ravi ruling with grabs | One 0.1 s grab set 271.5–274.1 at 720p decides all four (±0.1 s; tag count in pre-dim 271.5 grab + `flower/vessels.json` pins). Unblocks A4 onsets/count. |
| B10 B041 r2 + r8 | When do photo thumbnails fade/disappear after 270.16? Are the 5 raw C-pass bullets confirmed/corrected/rejected? | Ravi marks each bullet CONFIRMED / CORRECTED (with text) / REJECTED | 0.1 s grabs from 270.16 through B042 until absent decide thumbnail exit (cross-write B9 r4); Ravi review decides bullets. Unblocks A3 exit key. |
| B11 partial-row remainders | B041 r7: were visual/story times derived from wrong clock (shift +3.36 s) or strike to `time TBD — re-measure on cut clock`? B041 r10 / B042 r7: exact shared paths + render/commit state? | Shift only values proven wrong-clock-derived; otherwise strike/re-measure. List actual paths, replace unnamed "map prims" | Reviewer checks each shifted value against cut grabs; existence-check of timeline/port/vessels/prims and rendered frames vs cut. Full rows 7/10 must not be marked done from A2–A4 alone. |

Hand-off builds B041 row 5 / B042 row 10 stay blocked until B1–B11 resolve as applicable; no decision taken here.

## Load-bearing claims (3)

1. Exactly 7 sub-edits (A1–A7) can be applied with no ruling and no new measurement; every other B041–B042 row needs a ruling, a listen, or a grab/waveform measurement first.
2. B041 rows 7/10 and B042 row 7 are only partially apply-ready — applying A2–A4 does not close those rows, and marking them done would be objectively wrong.
3. Applying A1–A7 still leaves plan_ready: no, verified: 0, gaps_closed: 0 until the edits land in the shared files and Ravi (reviewer ≠ owner) reviews them.

Counts: A apply-ready 7; B blocked 11 items covering 8 ruling rows (B041 r1,3,4,6; B042 r1,6,9,11) + 10 measurement/review rows (B041 r2,8,9; B042 r2,3,4,5,8,12c,13) + 3 partial-row remainders; claims 3; plan_ready no; verified 0; gaps_closed 0; duplicates 0.
