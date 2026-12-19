# BEAT-B043 — FAIL (RV-B1b, beat, 2026-12-19 17:05 EST)

- **pdf_match**: U4 v7 P11-P12 vs frames: P11 toys large on the tray FRONT RIM with wake; film toys small at mid/back tray right of the stem. P12: the two strong arrows lean down toward the toys, run nearly parallel, tips glowing where they almost touch, plates re-stand above each toy (houseboat left, cutter right) with dashed leaders up from each toy; film keeps the P10 layout (arrows vertical and merged into one stroke, plates where they were) and the cutter plate sits over the arrow tips
- **transcript**: G5 PASS: locked B043 line
- **anchors**: W23 fix retimed tip-glow to projected tips (487,445)/(500,441); glow visible at end frame but behind/under the cutter plate
- **gate**: my run 'python3 vb_gate.py B043' 17:04 EST exit 0, pass=true G1-G7; frames sha256 08938.png:710f34300e654974 09012.png:3c2cadc354516af1 09085.png:71b83345a2da9926 
- **evidence_looked**: hidden_files/video_build/evidence/B043/08938.png, 09012.png, 09085.png beside unit-04/panels_v7/p11.png, p12.jpg; sheets review_line/rvb1b_scratch/ev-B043.png, b043-zoom.png

Problems:
- [major] The beat's teaching image (P12: two strong arrows nearly parallel, tips glowing where they almost touch = 'comes close ... in size, history, and speed') does not read: the two selected arrows stand vertical and overlap into one stroke, and the light-green 'cutter' plate is drawn over their tips, so the tip-glow that carries 'close' is mostly hidden. P12 leans both arrows toward the toys with the plates moved clear (houseboat left, cutter right above its toy). A gate pass that looks wrong is a FAIL. — evidence: evidence/B043/09085.png (end-0.3: glow under cutter plate at ~(487-500,445), arrows merged) vs unit-04/panels_v7/p12.jpg; zoom rvb1b_scratch/b043-zoom.png
- [major] Keep reason is still provisional/false for P11: the toys are not on the tray front rim (they sit mid/back tray, ~120-140 px) and only one dashed leader runs from the plates' tip area to the cutter; P12's leader from the houseboat toy up to its plate is absent — evidence: evidence/B043/08938.png, 09012.png vs panels_v7/p11.png (toys on front rim with wake), p12.jpg (two leaders)
- [minor] houseboat toy is the beige-cabin houseboat18 asset vs panel teal hull/cream cabin (asset-line gap W23 already noted) — evidence: 09012.png vs p12.jpg

Staging commit: None. Fallback: False. First review; G6 frames produced by RV-B1b. Fix direction: move/scale the plates and the two selected arrows to P12 positions (beat nodes/tracks over the legacy flower, reuse existing plate/arrow art) and place the pair on the front rim per P11.
