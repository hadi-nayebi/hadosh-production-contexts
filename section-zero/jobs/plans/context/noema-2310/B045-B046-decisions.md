---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B045-B046-DECISIONS
updated: "2026-12-11 23:10 EST"
---
# B045-B046 decisions — Ravi rulings / measurements only
Sources: stage-2305/B045-fixpacket.md + B046-fixpacket.md only. Local = NOT DONE until shared; reviewer: Ravi, no self-review.
Apply-ready skipped: 5 row-edits (B045 rows 9,11,12; B046 rows 7,10) + B045 row-4 label correction — closure dependencies of rows B045-11/12, B046-7 still listed below.

## Ranked blocking-first (one line per decision)
1. B045 row7 (+row1) | RULING: Who integrates B045 into live, which collection? | Options: (a) Ravi integrates (b) noema builds on muse/sz-jobs for Ravi merge (c) defer | Rec: (b) | Unblocks: EVENTS x13 testable, rows 1/2/13 measurement.
2. B046 row5 | RULING: Who integrates B046, collection b046-050? | Options: (a) Ravi integrates (b) noema builds on muse/sz-jobs for Ravi merge (c) defer | Rec: (b) | Unblocks: film_range/film_t0 measurement post-build.
3. B046 row6 | RULING: Does B046 entry cite walkthrough step6 or picture? | Options: (a) picture wins, walkthrough cite struck (b) walkthrough wins, entry re-scoped B047-B048 (c) Hadi direction call | Rec: (a), consistent with B045 cut-wins | Unblocks: B046 scope/build (if b, scope edit precedes build).
4. B045 row11 | MEASUREMENT: Named Ravi final clip, path/duration/word onsets? | Options: measure Ravi take onsets (move/this/size/this/history/lift/speed/end) + Ravi listen; placeholder/clone never final | Rec: obtain+measure Ravi clip, clone times stay clone-only | Unblocks: Ravi-only closure.
5. B046 row7 | MEASUREMENT: Named Ravi clip, path and 'fourth'/'number' onsets? | Options: generate/name Ravi clip + Ravi listen; clone fourth.wav retired, never final | Rec: obtain+measure Ravi clip | Unblocks: Ravi-only closure, row9 timing.
6. B045 row1 | MEASUREMENT: Built B045 film_range in player timeline? | Options: record measured start-end post-build; do not estimate from CLOCK 284.94 | Rec: integrator records in B045.md | Unblocks: row2, timing lock.
7. B045 row2 | MEASUREMENT: Built B045 film_t0 value? | Options: record measured; equals film_range start or offset explained same edit | Rec: measure with row1 | Unblocks: timing lock.
8. B046 row5 | MEASUREMENT: Built B046 film_range and film_t0 values? | Options: record both post-build; film_t0 = film_range start or offset explained | Rec: measure after ruling 2 | Unblocks: timing lock.
9. B045 row4 | MEASUREMENT: 0.5s cut frames 284.94-291.44 confirm EVENTS rows? | Options: table frame-time vs confirmed/corrected per row; derived cues stay `derived` until confirmed | Rec: C-pass grid to 291.5 | Unblocks: EVENTS/cue closure, row13.
10. B046 row1 | MEASUREMENT: 0.5s C-pass grid over B046 cut span confirms events? | Options: table frame-time|event|confirmed/corrected; 1s rows superseded, not silently deleted | Rec: run C-pass (only 6 W frames now) | Unblocks: rows 4/11, event closure.
11. B045 row10 | MEASUREMENT: Beat start CLOCK 284.94 or final_clock 285.167? | Options: one `start:` from first frame/word onset, other `superseded:` with reason; delta 0.227s, do not average | Rec: C-pass decides from primary cut | Unblocks: single start value.
12. B046 row4 | MEASUREMENT: clock.cut_t0 from 'fourth' onset in cut audio? | Options: record measured + source file/frame; clone take times are not cut_t0 | Rec: C-pass measure | Unblocks: B046 clock lock.
13. B046 row9 | MEASUREMENT: 'fourth' timing 2.47-2.75 or 2.48-2.91? | Options: re-measure onset/offset from Ravi clip+cut, recompute slot reveal smoothstep(onset-0.15,onset+0.32), retain superseded labelled | Rec: neither clone value adopted by default | Unblocks: slot reveal timing.
14. B046 row11 | MEASUREMENT: Is '?' pulsed or revealed across slot reveal? | Options: record opacity/scale per 0.5s frame; spec = slide-only or pulse period/amplitude as shown | Rec: measure, do not assume reveal | Unblocks: '?' spec.
15. B045 row12 | MEASUREMENT: Generated bracket/arrow/ghost/tag asset shared paths? | Options: generate/name assets, rebuild BA-B045 from demonstrate(), delete houseboat-image-move keys, write exact paths | Rec: generate per apply-ready spec (skipped above) | Unblocks: B045 asset closure.
16. B046 row8 | MEASUREMENT: Does shared BA-B043 port provide bracket feature card? | Options: exactly one — extend BA-B043 exact path OR generate B046 card per spec + exact path; not both | Rec: check BA-B043 first | Unblocks: card PNG closure.
17. B045 row13 | MEASUREMENT: B045 exit state handed to B046 entry? | Options: post-C-pass record arrow/bracket/flower/tags/camera/end, copy verbatim as B046 entry; invent nothing pre-measurement | Rec: measure after row4 | Unblocks: B045->B046 continuity.
18. B045 row5 | MEASUREMENT: Axis mapping, 3D vectors, projection from demonstrate()? | Options: table axis 0->Size,1->History,2->Speed + exact vector/projection, amps 0.52/0.52/0.43, origin z=2.20977; source order if differs | Rec: record source order, not assumed | Unblocks: axis spec closure.
19. B045 row6 | MEASUREMENT: B041-B044 houseboat/cutter tags green as in cut? | Options: table beat|cut|build|match; mismatch = continuity edit for that beat, not B045 | Rec: compare cut frame vs shared build | Unblocks: continuity verdict.
20. B045 row8 | MEASUREMENT: CPT B041-B045 assigned C### ids? | Options: CPT worker runs + writes ids; until then blocking row stays, invent no ids | Rec: run CPT | Unblocks: concept-id closure.
21. B046 row3 | MEASUREMENT: CPT B046-B050 concepts and C### ids? | Options: CPT worker writes concepts + assigns ids; until then blocking row stays, invent no ids | Rec: run CPT | Unblocks: concept-id closure.
22. B045 row3 | MEASUREMENT: Beat-41.pdf contents, page-cited? | Options: append cited extracts (page+quote); if absent record exact absent path, no memory paraphrase | Rec: read workshop/beat-notes/Beat-41.pdf | Unblocks: primary-source closure.
23. B046 row2 | MEASUREMENT: Beat-42.pdf contents, page-cited? | Options: append cited extracts; if absent record exact absent path, no paraphrase | Rec: read Beat-42.pdf | Unblocks: primary-source closure.

Counts: rulings 3, measurements 20, apply-ready skipped 5 row-edits (+1 label correction). plan_ready: no, verified: 0, gaps_closed: 0.
