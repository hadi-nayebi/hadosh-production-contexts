# BEAT-B035 — FAIL (RV-B1b, beat, 2026-12-19 17:57 EST)

- **pdf_match**: U3 v5 P27-P29: start/mid (+0.3, +6.55) = P27 held picture, speedboat orange / houseboat mint near-parallel arrows. P29 (stamped 257.67 = beat +10.34) wants the speedboat tag already moved straight up to just under the centre dot, its arrow swung away. My extra frames: 07680 (beat +8.67, after 'Slide' w19 8.29) tag still home; 07730 (+10.34 = the P29 moment, after 'tray.' 9.91) tag STILL home; 07770 (+11.67, on 'changes.') tag under the centre dot = P29 picture; end-0.3 (+12.8) tag back home
- **transcript**: G5 PASS
- **anchors**: keep_legacy_picture; G1 note (17:05) claimed MATCH P27-P29 from the three central frames, none of which is in the slide window
- **gate**: evidence/B035/gate.json pass=true G1-G7 (central G6 17:00 EST); my extra capture frames 7680/7730/7770 (17:53 EST)
- **evidence_looked**: hidden_files/video_build/evidence/B035/07429.png, 07616.png, 07804.png + review_line/rvb1b_scratch/B035x/07680.png, 07730.png, 07770.png beside unit-03/panels_v5/p27.jpg, p29.jpg, p30.jpg; sheet review_line/rvb1b_scratch/ev-B023-B035x.png

Problems:
- [major] The slide is late against the line it illustrates: 'Slide the speedboat across the tray' (w19-w23, +8.29..+9.91) is spoken over a motionless fan, and at the approved P29 moment (+10.34) the tag has not moved; it reaches the centre dot only on 'changes.' (~+11.5..+11.7) and is home again by beat end, so the move is on screen ~1 s. Fix: start the slide on 'Slide' (+8.29) so the tag sits under the centre dot by 'tray.' (+9.91) and holds through 'Its size or history changes' — evidence: review_line/rvb1b_scratch/B035x/07730.png (P29 moment, tag at home) vs unit-03/panels_v5/p29.jpg; B035x/07770.png; unit-03.json B035 audio.words
- [minor] the tag returns home before B035.1 starts, while P30 records the (defect) frozen mid-slide picture through 'So speed needs its own direction'; returning home is acceptable as P30's freeze is a recorded film defect — evidence: hidden_files/video_build/evidence/B035/07804.png, evidence/B035.1/07822.png

Staging commit: None. Fallback: False. First review. Central frames alone cannot show this beat; the extra frames at the P29 moment were needed.
