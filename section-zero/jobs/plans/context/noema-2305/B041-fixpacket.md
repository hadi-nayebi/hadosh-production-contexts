---
beat: B041
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B041-FIXPACKET
updated: "2026-12-11 23:05 EST"
---
# B041 fix packet (awaiting Ravi review; no self-review verdict)

Sources only: stage-2300/B041-gapclosure.md (10 rows), stage-2250/B041-planready.md + B041-audio-ravi-audit.md, stage-2255/B041-assets-handoff.md. Zero GitHub/Drive calls; stale local context not re-fetched. Each row: apply-ready edit, exact measurement step, or ruling question for Ravi (options + recommendation). Nothing here closes a gap until applied/shared and Ravi-reviewed.

| # | Fix (apply-ready unless marked RULING/MEASURE) |
|---|---|
| 1 film_t0 unmeasured | RULING for Ravi: A) rule cut-time hand-off (267.66–270.24) sufficient, delete gaps[0] with reason recorded; B) require measured film_t0/film-cut offset before plan_ready. Recommendation: B unless integrator confirms in writing that cut-time alone places the beat — no source in trio states that. If B: MEASURE offset of "Which" onset (cut 267.65–267.70) in film clock, record film_t0 = that onset, method + frame/waveform evidence. |
| 2 thumbnail fade keys | MEASURE (C pass, lands in B042): 0.1 s cut grabs from 270.16 through B042 until thumbnails absent; record last fully-opaque t, first fading t, first absent t. Then edit context: old `gaps[4]: photo thumbnails timing/fade keys` -> new `thumbnails opaque through <t1>; fade <t2>–<t3>; absent from <t3> (0.1 s grabs, <date>)`. No values invented here. |
| 3 ChatGPT numbering | Partial apply-ready edit (source-supported): old `open_questions[2]: … flower 'beat 39' and pair 'Beats 40-41' map to which of our ids?` -> new `beat 39 = B041+B042 joined (39-search.wav = B041 take; 39-pair.wav = B042 take, code-clock 5.65 s); pair 'Beats 40-41' mapping UNRESOLVED`. RULING for remainder: A) Ravi maps 'Beats 40-41' to our ids; B) rule them out-of-scope for B041. Recommendation: A, since trio gives no basis for B. |
| 4 OPEN-2 clock map | RULING for Ravi: A) rule pair rings out of B041 (per c-no-pair-rings: no tip rings anywhere in B041; code 6.2/7.35 s fall outside 2.58 s cut beat), close OPEN-2 as not-applicable to B041; B) require measured code-t→cut-t map. Recommendation: A — it is the only option the trio evidence supports. If A, edit: old OPEN-2 bullet -> new `OPEN-2 CLOSED-BY-RULING <date>: rings out of B041; no code-t→cut-t map needed for B041 (map, if needed, belongs to B042)`. |
| 5 EVENTS live unbuilt (6 rows) | No edit can close this. Exact hand-off step once rows 1/4/9/10 resolve: integrator builds collection/fragment `b041-045`, cut 267.66–270.24, still-hold assets (row 10), audited audio (row 9); then fill live t for all 6 EVENTS rows from player and record parity per row. Until then edit header only: append `HAND-OFF BLOCKED on rows 1,4,9,10 of B041-FIXPACKET`. |
| 6 CONCEPTS C### pending | RULING for Ravi: A) assign CPT B041–B045 run + CONCEPTS.md ledger to a named owner (noema or other) as its own job; B) rule C### ids not required for B041 plan_ready, record reason. Recommendation: A if concept ids gate later beats, else B — trio is silent, so noema cannot pick. Do not invent C### ids. |
| 7 wrong-clock rows inline | Apply-ready edits: old `cut_range [264.3,268.467]` -> new `cut_range [267.66,270.24]` (measured cut, "Which" onset 267.65–267.70, "way." ends 270.14+0.10). For visual[0]/[1] cut times and story[1] spec times: trio states only that they are 3.36 s early, not their exact old values, so exact step = add 3.36 s to each such time OR strike and replace with `time TBD — re-measure on cut clock`; do not shift blindly if a value was not derived from the wrong clock. Reviewer checks each shifted value against cut grabs. |
| 8 C-pass 5 raw bullets unchecked | Exact step for Ravi: mark each of the 5 bullets CONFIRMED / CORRECTED (with corrected text) / REJECTED in shared context; still-hold reliance is provisional until then. No noema edit substitutes (reviewer ≠ owner). |
| 9 voice identity unproven | MEASURE/LISTEN (reviewer ≠ owner): listen to exact `flower/39-search.wav` in full; record speaker identity (Ravi only / other), exact words vs "Which two arrows still point almost the same way?", measured duration, first-speech onset/offset, hash/format. PASS only if Ravi-only zero other voice, exact line, "Which" placeable at cut 267.66 (267.65–267.70), end by ~270.14, nothing past 270.24. FAIL/uncertain = name exact replacement Ravi clip to generate; never substitute adjacent `39-pair.wav`. |
| 10 sweep timeline/port conflict | Apply-ready spec edit to `plans/jobs/B41-J1/timeline.json` + `plans/jobs/BA-B041/port_b041.py`: delete all sweep-pulse/glint/camera-move/fade keys (incl. sweep pulses film 280.42+) and any pair tip-ring keys; replace with single still-hold key: 13-ray flower + opaque thumbnails, cutter present from start, held 267.66–270.24 (subject to row-2 exit measurement), zero rings. Then existence-check + list exact shared paths for timeline, port, `flower/vessels.json` (13 pins), flower/thumbnail prims — replace unnamed "map prims" with the actual file list. Reviewer inspects files, not this packet. |

## Load-bearing claims (max 3)
1. Only rows 3 (partial), 7 (cut_range), and 10 (spec) are apply-ready from trio evidence; rows 1, 4, 6 need Ravi rulings and rows 2, 8, 9 need measurement/review no packet can supply.
2. Row 4 recommendation (rings out) follows c-no-pair-rings already in sources; row 5 build cannot start until rows 1/4/9/10 resolve.
3. plan_ready stays no: this packet closes 0 gaps by itself.

## Objectively incorrect thing found and corrected
Stage-2255 asserts still-hold `267.66–270.24` with `all 6 in-beat 0.5 s frames noise-identical`, but its own grab evidence runs only `267.66–270.16` (6 grabs at 0.5 s spacing end at 270.16). The final 270.16–270.24 (0.08 s) is therefore extrapolated, not measured. Corrected here: measured still-hold = 267.66–270.16; 270.16–270.24 pending row-2 grabs. (Header-count and sharing-stamp errors were already flagged in stage-2255/2300 and are not repeated.)

Counts: gap rows addressed 10; apply-ready edits 3 (1 partial); ruling questions 4 (rows 1,3,4,6); measurement/review steps 4 (rows 2,5,8,9); plan_ready no; verified 0; gaps_closed 0; duplicates 0. Reviewer: Ravi.
