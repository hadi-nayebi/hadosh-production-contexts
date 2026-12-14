# UPDF-APPLY-U02-1 — producer report (dispatcher worker, 2026-12-13 22:22 EST)

Row 29005: anchor plans/context/B009.md to approved Unit 2 v5 PDF. A different reviewer re-measures.

## STATS
- grep unit_pdf in plans/context/B009.md = 1 (one `unit_pdf:` line).
- sha256 plans/context/units/unit-02-APPROVED-v5.pdf = b07e4a918420ea08b0b6bae0efc36868c1f1562a592e41d0c106d6c34620e1fe, matches the unit_pdf line.
- Panel equality script vs plans/context/units/unit-02/desc_v5.json P1-P3: text/range/frame_t/moves/beat_local all True for 3/3 panels (P1 38.212-40.092 frame 40.0; P2 40.752-41.932 frame 42.5; P3 42.232-45.412 frame 45.3).
- citegate plans/context/B009.md exit 0 (before and after edit).
- 5 governing lines stamped superseded; gaps_closed=0 json_writes=0.
- Not the last U02 anchor (29092-29532 pending), so row 29572 left waiting-apply.

## CLAIMS
- B009.md now carries the unit_pdf line and a UNIT 2 STORYBOARD (live v97 screen clock + beat-local) block copied verbatim from desc_v5.json panels P1-P3 (spoken text, t0-t1, frame_t, beat_local, frame_local, moves).
- Contradicting governing lines stamped 'superseded by approved Unit 2 PDF (APPROVED.md)': CLOCK cut-speech line, narration+take, oned events, OPEN camera clock, unit1_anchor (frame 39.90 vs approved 40.0). Stamp wording avoids the unit_pdf token so grep unit_pdf stays 1.
- Approval source: plans/context/units/unit-02/APPROVED.md (Hadi 2026-12-13 21:48 EST, 100%).
