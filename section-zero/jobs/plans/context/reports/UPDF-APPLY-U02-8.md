# UPDF-APPLY-U02-8 — producer report (dispatcher worker, 2026-12-13 22:34 EST)

Row 29332: anchor plans/context/B016.md to approved Unit 2 v5 PDF. A different reviewer re-measures.

## STATS
- grep unit_pdf in plans/context/B016.md = 1 (one `unit_pdf:` line).
- sha256 plans/context/units/unit-02-APPROVED-v5.pdf = b07e4a918420ea08b0b6bae0efc36868c1f1562a592e41d0c106d6c34620e1fe, matches the unit_pdf line (prefix b07e4a918420).
- Panel equality script vs plans/context/units/unit-02/desc_v5.json P15-P16: text/range/frame_t/beat_local/frame_local/moves all True for 2/2 panels (P15 89.616-94.376 frame 92.004; P16 95.076-96.676 frame 96.504). Block generated from desc_v5.json, not retyped.
- citegate plans/context/B016.md exit 0.
- 7 governing lines stamped superseded; gaps_closed=0 json_writes=0.
- Not the last U02 anchor (29492 U02-12 and 29532 U02-13 claimed at 22:34 EST), so row 29572 left waiting-apply.

## CLAIMS
- B016.md now carries the unit_pdf anchor line and a UNIT 2 STORYBOARD (live v97 screen clock + beat-local) block with P15-P16 copied verbatim from plans/context/units/unit-02/desc_v5.json (spoken text, t0-t1, frame_t, beat_local, frame_local, moves).
- Contradicting governing lines stamped 'superseded by approved Unit 2 PDF (APPROVED.md)': CLOCK cut-speech line, PROPOSED vessel-stickers-scale idea, PROPOSED tick-ghosts idea, TX verdict-change (Maybe→But) line, S/C visible-defects plan-fix line (guide fades in place vs adopted slide-in), OUR FRAMES ours@86.00 p15 and ours@90.50 p16 (v1 clock). Stamp wording avoids the unit_pdf token so grep unit_pdf stays 1.
- Approval source: plans/context/units/unit-02/APPROVED.md (Hadi approved Unit 2 v5 100% 2026-12-13 21:48 EST).
- Note: the anchor block + CLOCK stamp were already present in B016.md at 22:29 EST (concurrent duplicate write, no report/flip followed); this worker verified the block verbatim against desc_v5.json, added the remaining 6 stamps, ran the Check, and flipped/committed the row.
