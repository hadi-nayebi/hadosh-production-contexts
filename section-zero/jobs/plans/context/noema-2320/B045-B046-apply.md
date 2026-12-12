---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B045-B046-APPLY
updated: "2026-12-11 23:20 EST"
---
# B045-B046 APPLY packet — apply-ready now vs ruling/measurement-blocked
Sources: stage-2315/B045-B046-measure.md, stage-2310/B045-B046-decisions.md, and the exact old->new text those cite in stage-2305/B045-fixpacket.md + B046-fixpacket.md. Local queue = NOT DONE until shared on muse/sz-jobs; reviewer Ravi, no self-review. No GitHub/Drive calls made for this packet.

## Load-bearing claims (max 3)
1. Section A (6 edits: 5 rows + 1 label) can be applied to shared plans/context/B045.md / B046.md now with no Ravi ruling; applying them closes 0 gaps until Ravi review (fixpackets B045 claim 2, B046 claim 2).
2. Everything else is blocked: 3 rulings + 20 measurements (decisions counts); no clock, film_range/film_t0, cut_t0, or word onset may be invented to unblock them.
3. The computer primary package decides none of the blocked timings: move/lift(exact)/end occur 0 times there, and its `fourth` 0.59033-0.91033s relative to computer beat 49 start is a different take/numbering, matching neither candidate 2.47-2.75 nor 2.48-2.91 — do not insert it as B046 timing (measure claims 1-2).

## (A) Apply-ready NOW — exact old -> new, no ruling needed
A1. B045 row11a: old `"use": "clone voice (final once wording locked)"` -> new `"use": "RETIRED clone — never final (Ravi-only)"` [stage-2305/B045-fixpacket.md row 11].
A2. B045 row11b: old `"asset": "our Ravi placeholder assets/audio/voice/placeholder-ravi/B045_ravi.wav (branch 71977c5)"` -> new `"asset": "PENDING Ravi final clip — path/duration/Ravi word onsets (move/this/size/this/history/lift/speed/end) to be measured from Ravi take; placeholder is not final"` [B045-fixpacket row 11]. Clone times stay clone-only.
A3. B045 row12 spec: old `bracket strip: generate from strip() spec (font pfont, rounded rect fill (238,231,209,246) outline (154,145,118))` -> new `bracket strip: generate from strip() spec (font NotoSans 30, rounded rect fill (238,231,209,246) outline (154,145,118), rust highlight (149,70,32), x=132,y=562 1280x720) — asset path PENDING` [B045-fixpacket row 12]. Asset generation/paths remain B-blocked (B15 below).
A4. B045 row4 label: old `CLOSED (grid laid)` -> new `OPEN — grid laid, 0.5s cut-frame confirmation owed` [B045-fixpacket, objectively-incorrect correction; apply before any gaps_open recount].
A5. B046 row7: old `{"item": "workshop/voice/fourth.wav (ChatGPT clone take of the exact line)"}` -> new `{"item": "RETIRED clone workshop/voice/fourth.wav — never final (Ravi-only); PENDING Ravi clip for: To give purpose a direction of its own, we'd need a fourth number. — shared path + measured 'fourth'/'number' onsets to be recorded from Ravi take"}` [stage-2305/B046-fixpacket.md row 7].
A6. Count corrections, conditional only (no ruling, but precondition): B045 row9 old `duplicates: 13` -> new `duplicates: 0` plus `gaps_open: <recounted listed rows>`, and B046 row10 old `gaps_open: 7` -> new `gaps_open: 11` and old `duplicates: 13` -> new `duplicates: 0` — ONLY in the same commit as the deduped body; if body unchanged, leave counts as-is. Never `gaps_open: 6` for B046 (objectively wrong, B046-fixpacket correction) [B045-fixpacket row 9; B046-fixpacket row 10].

## (B) Blocked — exact question for Ravi, options, deciding measurement
Rulings (decisions 1-3):
B1. B045 row7+1: Who integrates B045 into live, which collection? (a) Ravi integrates (b) noema builds on muse/sz-jobs for Ravi merge, rec (c) defer. Deciding: Ravi ruling; then EVENTS x13 / rows 1,2,13 become measurable.
B2. B046 row5: Who integrates B046, collection b046-050? (a) Ravi (b) noema on muse/sz-jobs for Ravi merge, rec (c) defer. Deciding: Ravi ruling; then film_range/film_t0 measurable post-build.
B3. B046 row6: Does B046 entry cite walkthrough step6 or picture? (a) picture wins, walkthrough cite struck, rec (b) walkthrough wins, entry re-scoped B047-B048 (scope edit before build) (c) Hadi direction call. Deciding: Ravi/Hadi ruling.

Measurement-blocked (decisions 4-23; question = what value/path, options = rec vs forbidden shortcut, deciding measurement named):
B4. B045 row11 Ravi clip path/duration/onsets (move/this/size/this/history/lift/speed/end)? Rec: obtain+measure named Ravi take + Ravi listen; clone/placeholder never final. Computer primary cannot supply move/lift/end (measure claim 1).
B5. B046 row7 Ravi clip path + `fourth`/`number` onsets? Rec: generate/name Ravi clip + listen; clone fourth.wav retired. Computer `fourth` 0.59-0.91s relative does not decide (measure claim 2).
B6. B045 row1 film_range? Rec: integrator records measured player start-end post-build; never estimate from CLOCK 284.94.
B7. B045 row2 film_t0? Rec: measured with B6; equals film_range start or offset explained in same edit.
B8. B046 row5 film_range + film_t0? Rec: record both post-build after B2; film_t0 = start or offset explained.
B9. B045 row4 EVENTS confirmed? Rec: 0.5s cut frames 284.94-291.44, frame-time vs confirmed/corrected per row; derived cues stay `derived` until confirmed.
B10. B046 row1 events confirmed? Rec: 0.5s C-pass grid over cut span; 1s rows superseded, not silently deleted.
B11. B045 row10 start CLOCK 284.94 or final_clock 285.167 (delta 0.227s)? Rec: C-pass from first frame/word onset, one `start:`, other `superseded:` with reason; do not average.
B12. B046 row4 clock.cut_t0? Rec: measured `fourth` onset in cut audio + source file/frame; clone times are not cut_t0.
B13. B046 row9 `fourth` 2.47-2.75 or 2.48-2.91? Rec: re-measure from Ravi clip+cut, recompute slot reveal smoothstep(onset-0.15,onset+0.32), retain superseded labelled; neither adopted by default.
B14. B046 row11 `?` pulsed or revealed? Rec: opacity/scale per 0.5s frame across slot reveal; spec follows frames, not assumption.
B15. B045 row12 bracket/arrow/ghost/tag shared asset paths? Rec: generate per A3 spec, rebuild BA-B045 from demonstrate(), delete houseboat-image-move keys, write exact paths.
B16. B046 row8 bracket feature card? Rec: check shared BA-B043 first; exactly one of extend BA-B043 (exact path) OR generate B046 card (exact path), not both.
B17. B045 row13 exit state to B046 entry? Rec: post-C-pass record arrow/bracket/flower/tags/camera/end, copy verbatim as B046 entry; invent nothing pre-measurement.
B18. B045 row5 axis mapping/vectors/projection? Rec: table axis 0->Size,1->History,2->Speed + exact vector/projection, amps 0.52/0.52/0.43, origin z=2.20977, in source order if it differs.
B19. B045 row6 B041-B044 tags green as in cut? Rec: table beat|cut|build|match; mismatch = continuity edit for that beat, not B045.
B20. B045 row8 CPT C### ids B041-B045? Rec: CPT worker runs and writes ids; invent none meanwhile.
B21. B046 row3 CPT concepts/C### B046-B050? Rec: CPT worker writes them; invent none meanwhile.
B22. B045 row3 Beat-41.pdf contents? Rec: page-cited extracts from workshop/beat-notes/Beat-41.pdf; if absent, exact absent path, no paraphrase.
B23. B046 row2 Beat-42.pdf contents? Rec: page-cited extracts; if absent, exact absent path, no paraphrase.

Counts: A apply-ready 6 edits (5 rows: B045 9,11,12 + B046 7,10, plus B045 row4 label; A6 conditional on dedupe), B blocked 23 (3 rulings + 20 measurements), claims 3, plan_ready no, verified 0, gaps_closed 0, duplicates 0. NOT DONE until shared + Ravi review.
