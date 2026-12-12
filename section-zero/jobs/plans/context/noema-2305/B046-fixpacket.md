---
beat: B046
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B046-FIXPACKET
updated: "2026-12-11 23:05 EST"
---
# B046 fix packet — apply-ready edits / measurements / ruling questions
Sources: stage-2300/B046-gapclosure.md (11 rows) + stage-2250/B046-{planready,audio-audit}.md + stage-2255/B046-assets-handoff.md. Stale-local B046.md basis, NOT shared-fresh; ZERO GitHub/Drive. No self-review verdict; reviewer: Ravi. Local = NOT DONE until shared.

## Load-bearing claims (max 3)
1. 0/11 gaps close from text alone: rows 1,4,5,9,11 need C-pass/clip measurement, 7 needs a Ravi clip, 8 needs card resolution.
2. Text-only apply-ready edits exist now for rows 7(clone retirement),10(count correction) — exact old->new below; applying them closes 0 gaps until Ravi review.
3. plan_ready: no, verified: 0 until execution in shared plans/context/B046.md + Ravi review.

## Gap rows -> exact action
1. C pass 0.5s owed (only 6 W frames) — MEASUREMENT: 0.5s grid over B046 cut span, event table frame-time|event|confirmed/corrected; 1s-sample rows marked superseded, not deleted silently.
2. Beat-42.pdf not read — READ: open Beat-42.pdf, append page-cited extracts to B046.md, replace `Beat-42.pdf still not read.` with `Beat-42.pdf read <date>, cited pp.<n>`; if absent in shared tree record exact absent path, do not paraphrase.
3. CPT B046-B050 not written, no C### — MEASUREMENT: CPT worker writes concepts, assigns C###, edits ids into B046.md; until then explicit blocking row stays, no invented ids.
4. clock.cut_t0 unmeasured — MEASUREMENT: word onset of 'fourth' in cut audio (C pass), edit old `clock.cut_t0: unmeasured — need word onset of 'fourth' in cut audio (C pass)` -> new `clock.cut_t0: <measured> (source: 'fourth' onset, cut audio <file/frame>)`. Clone take times are not cut_t0.
5. film_range/film_t0 unmeasured, not built — MEASUREMENT post-build (record both, film_t0 = film_range start or offset explained) OR RULING for Ravi: name integrator + collection b046-050? Options: (a) Ravi integrates, (b) noema builds on muse/sz-jobs for Ravi merge, (c) defer. Rec: (b).
6. `entry is really B047-B048 — OPEN gap` walkthrough conflict — RULING for Ravi: does B046 entry cite walkthrough step6 or picture? Options: (a) picture wins, walkthrough cite struck, (b) walkthrough wins, entry re-scoped to B047-B048, (c) Hadi direction call. Rec: (a) consistent with B045 `cut wins`; if (b), B046 scope edit must precede any build.
7. Clone fourth.wav only, no Ravi clip — APPLY-READY EDIT now: old `{"item": "workshop/voice/fourth.wav (ChatGPT clone take of the exact line)"}` -> new `{"item": "RETIRED clone workshop/voice/fourth.wav — never final (Ravi-only); PENDING Ravi clip for: To give purpose a direction of its own, we'd need a fourth number. — shared path + measured 'fourth'/'number' onsets to be recorded from Ravi take"}`. Closing needs named/generated Ravi clip + Ravi listen; zero non-Ravi.
8. Bracket card no PNG / B043 dependency — MEASUREMENT first: check shared BA-B043 ports for feature card; then exactly one edit: either `card: extend BA-B043 <exact shared path>` OR generate B046 card/text layer `[ size, history, speed, ? ]` NotoSans 30px h49 radius5 x=132,y=562 fill (238,231,209,246) outline (154,145,118) labels (58,65,57) '?' rust (147,67,30) BGR, right-edge-only 24px slide, and write its exact shared path. Do not claim both.
9. 'fourth' timing conflict 2.47-2.75 vs 2.48-2.91 — MEASUREMENT: re-measure onset/offset from primary Ravi clip (row7) + cut; slot reveal = smoothstep(onset-0.15, onset+0.32) recomputed from measured onset; edit both conflicting rows to the measured value with source, superseded values retained labelled. Neither clone value is adopted by default.
10. duplicates=13, gaps_open 7 vs 6 — APPLY-READY EDIT (after dedupe): old frontmatter `gaps_open: 7` -> new `gaps_open: 11` (full listed open set, rows 1-11 here) and old `duplicates: 13` -> new `duplicates: 0` ONLY with deduped body in same commit; Ravi verifies count = listed rows. Not 6 (see below).
11. '?' pulsed or revealed? — MEASUREMENT: C-pass frames across slot reveal (row1/9 timing): record '?' opacity/scale per 0.5s frame; edit spec to `? reveal: bracket slide only` or `? pulse: <measured period/amplitude>` whichever frames show; spec must not assume reveal pre-measurement.

## Objectively incorrect thing found + corrected
Stage-2255 B046-assets-handoff `FIXED: use gaps_open=6 ... frontmatter must be corrected to 6` is objectively wrong per stage-2300 recount: 6 omits audio, card/B043, 'fourth' conflict, dedupe, '?' pulse. CORRECTED here: target is gaps_open=11 (row10 edit above); the =6 instruction must not be applied.
