---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B045-B046-APPLY-V2
updated: "2026-12-11 23:30 EST"
---
# B045-B046 APPLY packet v2 — corrected unconditional vs conditional/blocked
Sources read as plain text only: stage-2320/B045-B046-apply.md; stage-2325/B045-B046-verify.md (which cross-checked stage-2310/B045-B046-decisions.md, stage-2315/B045-B046-measure.md, stage-2305/B045-fixpacket.md, stage-2305/B046-fixpacket.md). Local queue = NOT DONE until shared on muse/sz-jobs; reviewer Ravi, no self-review. No GitHub/Drive calls made for this packet.

## (1) Corrected edits — unconditional separated from conditional

### Unconditional apply-now: A1-A5 only (5 labelled items = 5 literal edits; 3 rows B045-11, B045-12, B046-7 + B045 row4 label)
A1. B045 row11a: old `"use": "clone voice (final once wording locked)"` -> new `"use": "RETIRED clone — never final (Ravi-only)"` [stage-2305/B045-fixpacket.md row 11].
A2. B045 row11b: old `"asset": "our Ravi placeholder assets/audio/voice/placeholder-ravi/B045_ravi.wav (branch 71977c5)"` -> new `"asset": "PENDING Ravi final clip — path/duration/Ravi word onsets (move/this/size/this/history/lift/speed/end) to be measured from Ravi take; placeholder is not final"` [B045-fixpacket row 11]. Clone times stay clone-only; closing still needs B4.
A3. B045 row12 spec: old `bracket strip: generate from strip() spec (font pfont, rounded rect fill (238,231,209,246) outline (154,145,118))` -> new `bracket strip: generate from strip() spec (font NotoSans 30, rounded rect fill (238,231,209,246) outline (154,145,118), rust highlight (149,70,32), x=132,y=562 1280x720) — asset path PENDING` [B045-fixpacket row 12]. Asset generation/paths remain blocked (B15).
A4. B045 row4 label: old `CLOSED (grid laid)` -> new `OPEN — grid laid, 0.5s cut-frame confirmation owed` [B045-fixpacket, objectively-incorrect correction]. Must be applied before any gaps_open recount — which is why C1 below cannot be unconditional.
A5. B046 row7: old `{"item": "workshop/voice/fourth.wav (ChatGPT clone take of the exact line)"}` -> new `{"item": "RETIRED clone workshop/voice/fourth.wav — never final (Ravi-only); PENDING Ravi clip for: To give purpose a direction of its own, we'd need a fourth number. — shared path + measured 'fourth'/'number' onsets to be recorded from Ravi take"}` [stage-2305/B046-fixpacket.md row 7]. Closing still needs B5.

### Conditional/blocked: C1 (former A6) — NOT apply-now (1 labelled item = 4 literal field changes across 2 rows B045-9, B046-10)
Exact gate: apply ONLY in the same commit as the deduped body, after A4 and after the B045 gaps_open recount exists; if body unchanged, leave counts as-is (leave `duplicates: 13`). Both fixpackets gate it "ONLY with deduped body in same commit; if body unchanged, leave 13" (B045 row9; B046 row10). Do not apply C1 alone or with unchanged body.
C1a. B045 row9: old `duplicates: 13` -> new `duplicates: 0`.
C1b. B045 row9: old gaps_open text MISSING in apply/verify sources (flagged, invent nothing) -> new `gaps_open: <recounted listed rows>` — placeholder, not exact text; value = 13 minus Ravi-confirmed closures, to be recounted from listed rows after A4.
C1c. B046 row10: old `gaps_open: 7` -> new `gaps_open: 11`. Never `gaps_open: 6` for B046 (objectively wrong, B046-fixpacket correction).
C1d. B046 row10: old `duplicates: 13` -> new `duplicates: 0`.
Literal total if C1 gate is met: 9 field changes (A1-A5 = 5; C1a-C1d = 4). Until gate met, unconditional total is 5, not 6 and not 9.

## (2) Deduped blocked rulings / measurements / hand-offs (B1-B23; C1 above is separate conditional, not double-counted in B)
A/B overlap on rows B045-11/12 and B046-7 is closure dependency, not duplication — duplicates: 0. B1/B2 are distinct beats, not duplicates.

Rulings (3; exact questions, options, deciding hand-off):
B1. B045 row7+1: Who integrates B045 into live, which collection? (a) Ravi integrates (b) noema builds on muse/sz-jobs for Ravi merge, rec (c) defer. Deciding: Ravi ruling; then EVENTS x13 / rows 1,2,13 become measurable.
B2. B046 row5: Who integrates B046, collection b046-050? (a) Ravi (b) noema on muse/sz-jobs for Ravi merge, rec (c) defer. Deciding: Ravi ruling; then film_range/film_t0 measurable post-build.
B3. B046 row6: Does B046 entry cite walkthrough step6 or picture? (a) picture wins, walkthrough cite struck, rec (b) walkthrough wins, entry re-scoped B047-B048 (scope edit before build) (c) Hadi direction call. Deciding: Ravi/Hadi ruling.

Measurement-blocked (20; question = what value/path, options = rec vs forbidden shortcut, deciding measurement named):
B4. B045 row11 Ravi clip path/duration/onsets (move/this/size/this/history/lift/speed/end)? Rec: obtain+measure named Ravi take + Ravi listen; clone/placeholder never final. Computer primary cannot supply move/lift/end: move/lift(exact)/end occur 0 times there (measure claim 1).
B5. B046 row7 Ravi clip path + `fourth`/`number` onsets? Rec: generate/name Ravi clip + listen; clone fourth.wav retired. Computer `fourth` 0.59033-0.91033s relative to computer beat 49 start is a different take/numbering, matching neither candidate 2.47-2.75 nor 2.48-2.91 — do not insert it as B046 timing (measure claim 2).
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
No clock, film_range/film_t0, cut_t0, or word onset may be invented to unblock B4-B23.

## (3) Load-bearing claims (max 3)
1. Only A1-A5 are unconditional apply-now (5 literal edits, 3 rows + B045 row4 label), old->new exact vs cited fixpacket rows, needing no ruling/measurement; applying any A edit closes 0 gaps until Ravi review (plan_ready no, verified 0, gaps_closed 0).
2. C1 (former A6) is conditional/blocked, not apply-now: 4 literal field changes across B045-9/B046-10, gated on deduped body in the same commit plus B045 gaps_open recount after A4, and its B045 gaps_open new value is a placeholder (`<recounted listed rows>`), not exact text; old B045 gaps_open text is missing in sources.
3. Blocked B count is exact: 23 = 3 rulings (B1-B3) + 20 measurements (B4-B23), 1:1 in order onto decisions rows 1-23, duplicates 0; the computer primary package decides none of the blocked timings (B4/B5).

## (4) What verify proved wrong in v1 and what v2 fixes
- Wrong: "6 edits, apply-ready NOW" (v1 claim 1 and Counts line) — unit error. A1-A6 were 6 labelled items, not 6 edits: A1+A2 split row B045-11, A6 bundled rows B045-9+B046-10, so literal field changes = 9. V2 fix: counts stated as 5 unconditional literal edits + 4 conditional literal changes = 9 only if C1 gate met.
- Wrong: A6 labelled apply-ready now. Both fixpackets gate it "ONLY with deduped body in same commit; if body unchanged, leave 13", and B045 gaps_open new value is the placeholder `<recounted listed rows>` (13 minus Ravi-confirmed closures), not exact text. V2 fix: A6 moved to conditional/blocked as C1a-C1d with that exact gate, separated from unconditional A1-A5; placeholder and missing old B045 gaps_open text flagged, nothing invented.
- Wrong by omission: v1 hid that A4 must precede any gaps_open recount, so count corrections cannot be unconditional. V2 fix: A4 precedence stated in A4 and in C1 gate (recount after A4).
- Not wrong, retained unchanged: B blocked 23 (3+20, 1:1 decisions 1-23, duplicates 0); A row level (B045 9,11,12; B046 7,10 + row4 label, now split 3 unconditional rows + label vs 2 conditional rows); A1-A5 old->new fidelity; measure citations in B4/B5.

Counts: A unconditional 5 items / 5 literal edits (3 rows + label) / C1 conditional 1 item / 4 literal changes (2 rows) / B blocked 23 (3 rulings + 20 measurements) / ruling questions 3 / duplicates 0 / plan_ready no / verified 0 / gaps_closed 0. NOT DONE until shared + Ravi review.
