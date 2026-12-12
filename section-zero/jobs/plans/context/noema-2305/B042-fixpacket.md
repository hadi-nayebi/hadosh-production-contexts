---
beat: B042
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B042-FIXPACKET
updated: "2026-12-11 23:05 EST"
---
# B042 fix packet (awaiting Ravi review; no self-review verdict)

Sources only: stage-2300/B042-gapclosure.md (13 rows), stage-2250/B042-planready.md + B042-audio-audit.md, stage-2255/B042-assets-handoff.md. Zero GitHub/Drive calls; stale local context not re-fetched. Each row: apply-ready edit, exact measurement step, or ruling question for Ravi (options + recommendation). Nothing here closes a gap until applied/shared and Ravi-reviewed.

| # | Fix (apply-ready unless marked RULING/MEASURE) |
|---|---|
| 1 film_range / clock.film_t0 | RULING for Ravi: A) fill both from measured film placement (step: locate chosen cut t0, row 8, in film clock; record film_t0 + film_range with method); B) rule both not needed for hand-off, record reason, delete gaps[0]/gaps[1]. Recommendation: A unless integrator confirms cut-time alone suffices — trio does not state that. |
| 2+3 dim/green timing (same measurement) | MEASURE (C pass): 0.1 s cut grabs across 271.5–274.1; record first dimmed frame t, first green houseboat/cutter frame t, each ±0.1 s. Then edit: old gaps[3]/open_questions[0] -> new `dim onset <t>±0.1; green onset <t>±0.1 (0.1 s grabs, <date>)`. Expected search window only (not results): green ≈272.2–272.25 on 271.54 anchor or ≈272.48–272.54 on 271.833 anchor. |
| 4 B040 thumbnail exit | MEASURE in same grabs: record last fully-visible t, first fading t, first absent t for bottom-left thumbnails (present at 271.5). Edit open_questions[2] -> `thumbnails exit <t1>–<t2> (0.1 s grabs)`; cross-write result into B041 row 2. |
| 5 ring visibility at 720p | MEASURE: from row-2/3 grabs rendered/exported at 720p, record per ring (houseboat, cutter) visible yes/no + first/last visible t. If not visible at 720p, that is a FAIL to record, not to paper over; fix (ring size/contrast) needs Ravi ruling with the grab evidence attached. |
| 6 houseboat tag/chip conflict | RULING for Ravi: A) houseboat chip/tag required (cut shows cream 'houseboat' tag turning green ~272.0): noema creates/names chip asset with shared path, port cross-fades it like cutter chip; B) no chip (no-dup-names): port shows tag colour change only, conflicts[0] closed with reason. Recommendation: A if cut-is-floor governs (tag is in cut); B only if Ravi confirms no-dup-names overrides. Trio cannot decide; do not build either until ruled. |
| 7 port below cut | Apply-ready spec edit to `polish/plans/jobs/BA-B042/port_b042.py`: old behaviour `colour flash teal->green on rays + green cutter chip cross-fade; no dim of other rays, no tip rings` -> new: non-pair rays dim to 26%, tags to 30%, houseboat+cutter green (onsets from row 2/3 measurement), yellow tip rings houseboat 0.55–1.61 s and cutter 1.70–2.76 s beat-local re-anchored to chosen cut t0 (row 8), fixed camera, houseboat chip per row-6 ruling, settled tag count per row 12. Then render/commit state stated + existence-checked shared path; reviewer checks rendered frames vs cut, not this spec. |
| 8 OPEN-1 anchor 271.54 vs 271.833 | MEASURE to decide, do not average: in row-2/3 grabs + waveform, locate B042 voice onset ("Look") on cut clock; whichever anchor (271.54 CLOCK.md / 271.833 final_clock.json key 42) matches measured onset within 0.1 s wins; if neither, record measured t0 as new anchor. Edit: replace both-anchor text with single `cut t0 = <measured> (method, <date>); superseded anchor <other> struck`. All beat-local timings (rings, dim) re-anchor to this t0. |
| 9 walkthrough scope vs export | RULING for Ravi/Hadi: A) similarity argument spans B041–B045 (Hadi step 5): B043–B045 context must carry the argument thread; B) pair picture is B041+B042 only (pair.py beat 39 export): argument closes at B042. Recommendation: A, as the only Hadi-direction evidence in sources; export scope alone does not settle argument scope. Record ruling in B041+B042 context. |
| 10 EVENTS live unbuilt (5 rows) | No edit closes this. Exact hand-off step once rows 1/6/7/8/12/13 resolve: integrator builds collection/fragment `b041-045` with chosen cut range, corrected port, audited audio; fill live t for all 5 EVENTS rows from player, parity per row. Until then append to context: `HAND-OFF BLOCKED on B042-FIXPACKET rows 1,6,7,8,12,13`. |
| 11 CONCEPTS C### pending | RULING for Ravi: A) assign CPT B041–B045 + CONCEPTS.md ledger to named owner as own job; B) rule C### not required for B042 plan_ready with reason. Recommendation: same ruling as B041 row 6 (one decision, both beats). Do not invent ids. |
| 12 truncated claims, stray start, 13-vs-14 | Apply-ready edits: (a) mark each truncated claim (`story.why_here`, `visual.cut_by_half_second["272.0"]`, `conflicts[0].resolution_needed`) with suffix `— TRUNCATED IN SOURCE, DO NOT PLAN FROM; restore from primary source or delete` (restoration text not in trio, not invented here). (b) old narration `"start": 291.22` -> new `"start": null /* 291.22 struck: unexplained vs cut 271.833; set from row-8 anchor */`. (c) MEASURE count: count cream tags in a pre-dim grab (271.5) and pins in `flower/vessels.json`; edit the losing text (`13 vessels` vs `all 14 cream tags`) to the measured count with grab citation. |
| 13 placeholder Ravi clip + clone listed | Apply-ready edit now: append to context `EXCLUDED FROM BUILD: flower/39-pair.wav (ChatGPT clone take) — must not reach B042 build/root audio (Ravi-only)`. MEASURE/LISTEN (reviewer ≠ owner): exact `polish/plans/jobs/F5/wt/system/scenes/assets/audio/voice/placeholder-ravi/B042_ravi.wav` in full — identity Ravi-only zero other voice, words exactly "Look at the houseboat and the cutter.", measured duration reconciled vs speech 2.0/dur 2.8 (state delta), placement from row-8 anchor (never 291.22). Any FAIL/uncertain = generate/name final Ravi clip; placeholder status alone is not a pass. |

## Load-bearing claims (max 3)
1. One 0.1 s C-pass grab set (271.5–274.1, at 720p) is the measurement step for rows 2, 3, 4, 5, 8, and 12c — six rows, one job; no row among them closes without it.
2. Rows 6, 9, 11 (and row 1 if ruled not-needed) are Ravi/Hadi decisions trio evidence cannot make; rows 7, 12a/b, 13-exclusion are apply-ready edits.
3. plan_ready stays no: this packet closes 0 gaps by itself; build (row 10) is blocked on rulings + measurement + audio audit.

## Objectively incorrect thing found and corrected
Stage-2250 B042-planready quotes the missing item as `C pass 0.5 s cut-frame confirmation (dim/green timing to 0.1 s, tip rings)` — 0.5 s-spaced grabs cannot resolve an onset to 0.1 s, so that criterion as written is unmeetable-by-construction. Corrected here: all dim/green/anchor/thumbnail measurements specify 0.1 s grabs (rows 2–5, 8). (13-vs-14 count and sharing-stamp errors were already flagged in stage-2255/2300 and are not repeated.)

Counts: gap rows addressed 13; apply-ready edits 4 (rows 7, 12a, 12b, 13-exclusion); ruling questions 4 (rows 1, 6, 9, 11); measurement/review steps 7 (rows 2, 3, 4, 5, 8, 12c, 13-listen; row 10 = blocked hand-off); plan_ready no; verified 0; gaps_closed 0; duplicates 0. Reviewer: Ravi.
