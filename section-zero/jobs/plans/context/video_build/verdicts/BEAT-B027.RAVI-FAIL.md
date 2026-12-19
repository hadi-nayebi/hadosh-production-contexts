# BEAT-B027 — FAIL (RV-B1b, beat, 2026-12-19 18:00 EST)

- **pdf_match**: U3 v5 P11-P13 on FRESH frames (central G6 17:50): +0.3 guides still solid (P10 hand-over, acceptable); mid = film 182.53 s, the exact P12 moment (182.49): only one short brown line from the centre dot toward the yacht, NO arrows to the galleon or runabout and no projections; end-0.3 (+12.03) three brown arrows with dashed projections = the P12 picture, arriving where P13 wants the projections already faded
- **transcript**: G5 PASS
- **anchors**: keep_legacy_picture (W18 offline CONFIRM did not use frames)
- **gate**: evidence/B027/gate.json pass=true G1-G7 (central G6 17:50 EST)
- **evidence_looked**: hidden_files/video_build/evidence/B027/05300.png, 05476.png, 05652.png beside unit-03/panels_v5/p11.jpg, p12.jpg, p13.jpg; sheet review_line/rvb1b_scratch/ev-B021-027-028.png

Problems:
- [major] Arrows late: at the P12 moment (film 182.49, our mid frame 182.53) the three arrows to galleon/yacht/runabout have not drawn - only one partial brown line; they are complete only near beat end (~188.4). The line that names them is spoken over an empty plane. Fix: draw the three arrows on the P12 line (179.57-182.71) so they are complete by 182.49 — evidence: hidden_files/video_build/evidence/B027/05476.png vs unit-03/panels_v5/p12.jpg
- [major] P13 not reached: at end-0.3 the dashed projections to the axes are still fully drawn; P13 (183.11-186.59) has them faded so direction alone is the subject while 'a direction fits words... better than a single value' is spoken — evidence: hidden_files/video_build/evidence/B027/05652.png vs unit-03/panels_v5/p13.jpg

Staging commit: None. Fallback: False. Re-submitted 17:53 with fresh frames; confirms RV-B1 16:46 FAIL. Keep reason (P11-P13 match) is false on real frames.
