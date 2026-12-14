# Unit 4 storyboard — CHANGELOG v7 (UPDF-99-U04-V7, 2026-12-13 ~22:10 EST)

Base: v6 (sha 3343fb42…, 97.5, fresh v14 18/18). Builder: build_pdf_u04_v7.py panels_v7 unit-04-storyboard-v7.pdf v7.

1. **Truncated tag fixed by code** (Ravi decision: overlapping labels are objectively wrong). P8–P11 and P13–P17 read
   'houseboa' because the cutter plate (x 419–570, y 484–546) sat on the right end of the houseboat plate
   (x 237–456, y 475–532). `fix_tags_v7.py` moves the **houseboat plate 62 px screen-left** (x 175–394): gap to the
   cutter plate 25 px (≈ one cap height), 3 px clear of the photo card at its left. The cutter plate stays on its
   pole leader. The plate's hidden right end ("at") is taken from the same plate where it is unobstructed (P7 cream
   for P8/P9, P12 active green for the rest), colour-fitted per channel and cross-faded over 18 px; the background
   the move uncovers (x 395–456, never visible in any panel) is rebuilt from the tray rim right of the cutter plate
   and the level coracle-plate bottom. No hand drawing. Changed pixels: only x 175–456, y 475–532.
   Contrast (text vs plate, measured): cream 15.5–17.7:1, active 7.0–8.1:1 (evidence_v7/tag_contrast_v7.json).
2. **Why not the staging placement.** Staging (row 12295, 06:21) moved the cutter +130 px right instead. A fresh
   staging render of B040–B047 (work/u4v7/s01–s34, 21:55) shows that spot right above the B044 houseboat-home toy's
   plant/smoke and beside the B046 axes; in the comic panels it would cross the P15 SPEED drop line and the P16/P17
   vertical axis. So the PDF keeps the cutter on its pole and moves the houseboat; **film row 30025**
   (FILM-U04-TAGS-V7, lane noema, waiting_for AUDIO-BASE-100) makes the film match.
3. **P7–P9 arrow colour look note closed.** Measured median of the dark stroke pixels in the flower box: P8/P9
   panel (29,72,54) vs their own player frame (28,72,73) — greener. Per-channel transfer on stroke pixels only →
   (29,72,69); P7 (30,76,68) → (28,71,69).
4. **Visual narration added** (VISUAL_NARRATION_STANDARD, Hadi 21:41/21:48): VISUAL STORY per beat B036–B048 with
   times, WHY IT WORKS, and panel-by-panel pages with each still beside its own written description
   (VISUAL_NARRATION_v7.md, 18/18 `## P<n>` blocks). Narration gate result printed on page 1.
5. desc_v7: P8 'houseboa' sentence removed; changed panels carry "TARGET: tag placement corrected; film fix row 30025".
6. Score: comic 0.9 → 1.0 (both deductions closed with measurements). Fresh item read from fresh_status_v7.json
   (different fresh worker, changed panels + page 1 + narration).
7. Fresh checks v15–v17 (three different workers) found and the builder fixed: P7 green coracle ray caught by the teal
   recolour (mask now teal-only); P8/P9 coracle ray teal in the stamped art vs green frame (recoloured to frame green,
   median (37,111,61) vs (38,114,64)); page-1 header collisions and box padding; page titles cut at the right edge
   (headers truncate with '…', titles wrap); subtitle/consolidation contradicting the open fresh item; P11 'left to right'.
8. Fresh check v18 (different worker) PASS at sha 202c9c79; final rebuild f9f8d28d changes only score/status text (pages 1, 29).
