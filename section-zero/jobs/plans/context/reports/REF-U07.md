# REF-U07 — producer report (row 13058, 2026-12-13 08:39 EST)

## STATS
- REF rows: 13 = locked transcript lines 13 (plans/context/units/unit-07/TRANSCRIPT_LOCKED.md, 13 beat rows); words 235.
- ok 0 · missing 1 (B068.1 staging JSON key + audio take absent) · mismatch 12 (pre-lock staging narration + Ravi placeholder take on every staged beat).
- Beat-file cells exact 13/13 (plans/context/B075.1.md:17, all others :16, script substring check).
- PDF v1 balloons exact 13/13 (panels_v1.json joined == locked, asserted); panels P3-P8 OFF on arrow counts (fresh_check_independent_v1.md); v2 not landed, row 8554 pending.
- Caption CPS 18.3-24.0 (locked chars / v1 panel slot): all 13 over 17 target, 8 over 20 cap (STANDARDS.md:153).
- gaps_closed=0 json_writes=0 plan_ready=no. GitHub calls: 0 (local staging mirror work/12540/root only).

## CLAIMS
- plans/context/units/unit-07/REF.md:1 totals line lines 13 ok 0 missing 1 mismatch 12 with source sha256s.
- Staging fragments b066-071/b072-075a/b076-080/b081-082d beats[].written.narration all pre-lock wording, quoted per row in REF.md; B068.1 has no beat key in any fragment.
- Audio takes assets/audio/voice/placeholder-ravi/B0xx_ravi.wav exist for 12 beats, words == pre-lock final_script per asset notes, so ASR vs locked fails; B068.1 take missing; no skel-cap-b068 caption asset.
- Named gaps handed to SKEL-U row 10628 (JSON+audio) and UPDF row 8554 (P3-P8 arrows/label, P15 page order, arrow recount); 1-in-5 recount owed a different worker (CORE R18).
