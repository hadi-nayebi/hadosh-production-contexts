# BEAT-B045 — FAIL (RV-B1b, beat, 2026-12-19 17:30 EST)

- **pdf_match**: U4 v7 P14-P15 on FRESH frames after W23 fix: end-0.3 matches P15 (houseboat lifted, dashed drop line to ring + tray ghost, SPEED label). Start and mid do not match P14: at +0.3 the cutter and houseboat still sit as in P13 with arrows/labels already drawn; at mid (P14 moment) the houseboat is not at the tray centre - it and its ghosts float in the air beyond the tray's far edge, the History arrow is a bent zig-zag line, 'Size' floats off-tray at the right
- **transcript**: G5 PASS
- **anchors**: W23 nodes (Size/History/SPEED labels, ghosts, lift)
- **gate**: my run 'python3 vb_gate.py B045' 17:29 EST exit 0, pass=true G1-G7
- **evidence_looked**: hidden_files/video_build/evidence/B045/09251.png, 09332.png, 09413.png beside unit-04/panels_v7/p13.png, p14.png, p15.png; sheets review_line/rvb1b_scratch/ev-B045.png, b045-mid-zoom.png

Problems:
- [major] P14 composition broken at the panel moment: houseboat and both ghost copies hang in mid-air above/behind the tray's far rim instead of the houseboat sitting at the tray centre with ghosts sliding out ON the floor along a straight Size arrow (right) and History arrow (back). The 'History' arrow renders as a zig-zag (front-centre up to the far rim, then bending back), and the 'Size' label floats over the room at right, off the tray — evidence: hidden_files/video_build/evidence/B045/09332.png (mid), zoom rvb1b_scratch/b045-mid-zoom.png vs unit-04/panels_v7/p14.png
- [minor] at +0.3 the cutter is still on the tray and the Size/History labels and bracket are already visible before 'Move it this way' is spoken — evidence: hidden_files/video_build/evidence/B045/09251.png

Staging commit: None. Fallback: False. Fresh G6 frames after W23 keep-reject fix; still fails on P14. P15 lift part is good.
