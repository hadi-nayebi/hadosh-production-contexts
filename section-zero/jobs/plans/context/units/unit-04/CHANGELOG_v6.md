# Unit 4 storyboard — v5 → v6 (UPDF-99-U04, 2026-12-13 EST)
Art unchanged (stamped by Hadi on v4, 02:46). Consolidation only.

1. **One clock = live v97 (12f52f4b), mixed mode** (was staging). Every line is timed from word timestamps of the live take files (asr_live_u04_words.py → live_words_u04.json) placed at their liveclock.json clip t0, plus a **beat-local offset** (voice onset − live beat start) so the PDF survives the JSON re-compartment (BRIEF UPDATE 16:12). voices.ravi.time not read. CLOCK_TABLE.md rebuilt (v5 staging table kept as CLOCK_TABLE_v5.md). Timeline axis 263–336 s, red lines 264.6 / 334.3 s.
2. **Live film check page (new)**: heard vs locked per beat. Live B036 and B038 still play PRE-LOCK takes (film defect). 0 narration overlaps (min gap +0.321 s, B041→B042). Live B036–B039 picture = older live build (5 live frames, evidence_v6/live_v97_frames_263.5-289.5.png); B040–B048 audio-only.
3. **P17 description matches the picture** (Noema NOEMA_XCHECK_U04.md P17 WRONG): faint dashed orange trial lines on the tray floor at the houseboat corner (crop evidence_v6/p17_corner_crop_2x.png); the fade is PROPOSED, not in the panel.
4. **Split-balloon reading order** P12/P13/P14/P16/P17: placement code now requires balloon 2 fully below balloon 1 or to its right at the same height (Unit 1 v9 order); P17 uses a left-half ban for balloon 1 and more split points; drawn text logged to balloons_drawn_v6.json. Art unchanged.
5. **Noema F1–F8** fixed (see appendix): P1/P2 timed per sentence; no cut/staging seconds in picture text (P2/P6/P7/P8/P10/P11/P18); stale 4:16–5:30 not used; tally recounted 9/2/2; panel moment defined for every panel (own span end − 0.25 s); skeleton-take claims removed.
6. **Appendix**: real status of build rows 11151–11201 and asset rows 13148/13158/13168; Noema credited by file; her minor notes (P11 wake, P18 dot) recorded.
7. **Score inputs** read at build time: noema_status.json, fresh_status.json (fresh = 13/18 carry-over until Ravi checks the 5 re-lettered panels). Comic item 0.95 → 0.90 for the truncated "houseboa" tag (baked into stamped art + staging film; not repainted).
8. New check: transcript_check_u04.py (drawn balloons vs TRANSCRIPT_LOCKED.md, planted-case --test).

## v6 rebuild 2 (UPDF-99-U04, row 23430, 2026-12-13 ~19:15 EST) — sha df0b506d…
9. **Balloon bug fixed** (fresh_check_v9 OFF P12/P13/P14/P16/P17): `COMIC['new'] = p.get('visual') == 'new'` runs again as its own statement in panel_at, so the comic's own drawn content (toys, ghost boats, bracket, orange trials) is in the occupancy mask and balloons are placed clear of it. Re-placed: P12 (linked split, left wall + right wall, same height), P13, P14, P16 (top-right, stacked on the blurred wall).
10. **P17 keeps its authored sentence split.** Measured: with drawn content protected, no spot on the stamped art fits sentence 2 at the 42 px lettering floor (widest free column 288 px, narrowest balloon 303 px; all 12 alternative splits also fail). Balloon 1 "Where could its arrow go?" stays top-right inside the panel; balloon 2 breaks the frame and sits BELOW the panel, right-aligned under the caption (comic convention; covers no art). The timeline on that page moves down to make room. Recorded in balloons_drawn_v6.json (`outside_panel`).
11. The default balloon-1 ban zone no longer applies to P17 (it used pixel boxes against fractional coordinates, so it never matched anything; noted for P12–P16, where reading order is enforced by the order rule instead).
Art unchanged. transcript_check_u04.py: 13 beats, 18 drawn panels, 0 mismatches.

## v6 rebuild 3 (row 23430, 2026-12-13 ~20:05 EST) — sha 62b0cfab…
12. fresh_check_v9 v10 (14/18; OFF P10/P12/P13/P14 on faint plaques/ghost/rim): keep-outs added (+9 panel px = 7.2 native margin) for galleon plaque (P10/P12/P13), carrack (P12/P13), runabout (P12), tray back rim (P13), Size ghost (P14); in make_desc_v6.py and desc_v6.json. Lettering may drop to the 42 px LETTERING_STANDARD floor as a last resort (P12 b1, P13 b1, P14 b2).
13. Linked splits now prefer a phrase (comma) break and KEEP the comma (transcript_check caught "map," / "own," dropped: 2 → 0 mismatches). P16 now splits "…of its own,…" / "…we'd need a fourth number."
14. Page 1: "What changed" item and "What's left" list rewritten to match this build (5 items, fits its box).

## v6 rebuilds 4–5 (row 23430, 2026-12-13 ~20:40–21:05 EST) — sha 92289fed… → 20cad9ee…
15. Keep-outs are now tested against the drawn balloon OUTLINE plus a margin (`COMIC['kom']`, 14 px; 0 for P17), not just the text box. fresh v11 numbers fixed: galleon plaque right edge (P10/P12/P13), kayak + runabout (P13), pole (P16).
16. P13's two balloons now sit BELOW the panel (left then right) like P17 balloon 2; an extra row gap (190 px) under a top-row panel with outside balloons keeps the next row clear. P10's balloon moved to the bottom.
17. fresh v12 (14/18; OFF P12/P13/P16/P17): below-panel balloons now start ≥ 8 page px under the caption (oy +66 → +74); P12 cutter-plaque keep-out [0.558,0.643,0.705,0.743]; P16 pale fan-arrow-to-carrack keep-outs [0.46,0.34,0.56,0.40], [0.56,0.37,0.67,0.46]. Mirrored in make_desc_v6.py (`_K2`) and desc_v6.json.
Art unchanged. transcript_check_u04.py: 13 beats, 18 drawn panels, 0 mismatches.
18. fresh v13 (14/18; OFF P7–P10: single balloons sat on the sharp tray front rim, allowed by free_below 0.825): those four balloons now sit BELOW their panels on one line (OUTW 0.9), like P13. sha 00f38414…
