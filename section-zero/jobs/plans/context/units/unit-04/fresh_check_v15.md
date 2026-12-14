# Fresh check v15: Unit 4 storyboard v7 (independent checker, 2026-12-13 22:28 EST)

PDF: unit-04-storyboard-v7.pdf, sha256 `c6465cefdddba8ec55605c00e6ea0185b3d0082291ea6350a1723b22455aab26`, 29 pages.
Evidence crops: ~/workspace/section-zero/polish/work/u4v7/fresh/ (abbreviated F/ below). Nothing was edited.

## 1. Houseboat / cutter plates (P8–P11, P13–P17)
Pixel diff v5 → v7 (max channel diff >3 and >12, 1280×720):
- P10, P11, P13, P14, P15, P16, P17: diff bbox **x 175–456, y 475–532** exactly. 0 px outside the claimed box.
- P8, P9: bbox x 124–999 / 125–999, y 37–532. Outside the plate box, the changed pixels are the recoloured fan-arrow strokes (F/diffmask_p08.png, diffmask_p09.png), plus faint speckle (≤26 levels) inside tag letters (e.g. galleon, 47 px) where the stroke mask caught dark letter pixels. You can't see the speckle.
- P7 (arrow-only change): bbox x 140–981, y 37–479. Arrows only, but see item 2.

Per panel (F/tag_pNN.png, top = v6, bottom = v7, crop x150–650 y440–580 ×2):
| Panel | Verdict | Notes |
|---|---|---|
| P8 | CONFIRMED | 'houseboat' and 'cutter' whole, ~25 px gap, cream style kept |
| P9 | CONFIRMED | same as P8 |
| P10 | CONFIRMED | light-green active style kept |
| P11 | CONFIRMED | |
| P13 | CONFIRMED | |
| P14 | CONFIRMED | |
| P15 | CONFIRMED | |
| P16 | CONFIRMED | |
| P17 | CONFIRMED | |
Seen only when enlarged, not at page size (F/seam_p08.png, seam_p13.png, pg110-04.png):
- The rebuilt strip between the plates (x≈395–419) is a flat patch with a hard bottom edge at y≈532.
- On P10+ there is a thin dark vertical stub just left of the cutter plate border.
- The transplanted 'at' is very slightly lighter than 'housebo' (P16).
None of these shows at page size, so none counts as OFF. They are worth cleaning if the art is touched again.

## 2. Arrow recolour (P7–P9) vs groundtruth/v1 (F/arrow_cmp_p07–09.png = frame | v6 | v7)
- **P8: CONFIRMED.** Changed stroke pixels moved from median (27,68,50) to (28,71,68); the frame at the same pixels is (29,72,73). That's a fair match. The orange/yellow vertical arrow is unchanged, and the background/foliage region diff is 0.
- **P9: CONFIRMED.** Same numbers as P8.
- **P7: OFF.** The recolour also hit the distinct **green vertical ray down to 'coracle'**:
  - frame (30,117,66), v6 (34,116,66) (matched the frame), v7 (30,91,69).
  - It is now teal like the rest of the fan, so it lost the separate green the player frame shows. That's a regression against ground truth, and the changelog/narration don't mention it.
  - Crop: F/p07_vertical_arrow_gt_v5_v7.png (frame | v6 | v7). The P7 fan rays moved closer to the frame: (35,98,82) → (30,82,74), frame (30,72,74).
  - Fix: limit the stroke transfer to the teal fan rays and leave the green coracle ray (and the orange speedboat ray) alone.

## 3. Page 1: OFF
Header crop: F/p1_header.png (150 dpi), full page: F/pg-01.png.
- Score 85% is arithmetically right: fresh 0/14 and Hadi 0/1 missing, everything else full.
- Narration-gate line is present: "NARRATION GATE PASS … panel descriptions 18/18".
- **Overlapping text:** the green line "STAMPED 02:46 (v4) · v7: … clock live v97 mixed" runs under and touches the red/green right-column line "NARRATION GATE PASS: VISUAL STORY + WHY IT WORKS…". The last blue line ("PANELS v7 (fix_tags_v7.py …") sits on the box's bottom border. The header block is crammed.
- **Inconsistent subtitle:** under "Consolidated: 85%" it says "all checks done · left: Hadi 1%", while the checklist shows the fresh check ✗ 0/14 and "What's left" lists [fresh]. This comes from consolidation_v7.json `eta_final_est`.
- **File vs page mismatch:** consolidation_v7.json has `fresh_check` `done: 1.0` with stale v6 evidence (fresh_check_v6/v7/v8), while the page shows 0/14 (the build overrides it from fresh_status_v7.json). The JSON on disk does not match what the page prints.

## 4. Narration (VISUAL_NARRATION_v7.md + desc_v7 moves vs panels; F/panels_p9_p17.png, pg110-04.png, contact.png)
- VISUAL STORY B036–B048, WHY IT WORKS, and panel-by-panel pages (P1–P18, each still beside its own text) are all present. Gate: pass, 18/18, story 1146 words, why 1454 words.
- P1–P6, P8–P18: CONFIRMED. Details checked against the art:
  - P7: 12 plates (cutter absent).
  - P8: keepsake card mid-shrink at lower right; cutter plate on its pole beside the houseboat plate.
  - P9: all plates cream.
  - P10: card gone; pair dark green with light-green plates.
  - P11: white-blue cutter with wake beside the houseboat.
  - P13: portholes, plant, smoke, washing line.
  - P14: Size/History arrows, ghosts, bracket.
  - P15: lift, dashed drop, ghost ring, SPEED ↑.
  - P16: three axes and orange '?'.
  - P17: right-angle mark and faint dashed orange trials; fade marked PROPOSED.
  - P18: computer.
- Ring pulses, flash and glide are motion claims. All are consistent with desc_v7 'moves', with no contradictions.
- Minor: P11 adds "left to right", which isn't in the desc moves and can't be read from the still. It doesn't contradict anything, so not OFF.
- TARGET notes ("tag placement corrected; film fix row 30025") are clearly marked on P8–P11 and P13–P17. P12 correctly says its plates never overlapped.
- The P7 text "long rays recoloured by code to the frame teal" leaves out that the green coracle ray was turned teal too. That's covered by the item 2 OFF.

## 5. Balloons: CONFIRMED
- `transcript_check_u04_v7.py`: 13 beats, 18 drawn panels, **mismatches 0**.
- balloons_drawn_v7.json:
  - P7–P10 and P13 balloons sit below the panel.
  - P11, P14, P15, P16, P17 boxes are at the panel's top/right/left edges. None intersects the houseboat plate (175–456 × 475–532) or the cutter plate (419–570 × 484–546), scaled to panel size.
  - Visually clear at page size (pg110-04.png).

## Summary
OFF:
1. P7 green coracle ray recoloured to teal (frame and v6 green (30,117,66) → v7 (30,91,69)).
2. Page 1 header text overlaps/crams (STAMPED line vs NARRATION GATE line; PANELS line on the border).
3. Page 1 subtitle "all checks done · left: Hadi 1%" contradicts 85% / fresh pending.
4. consolidation_v7.json fresh_check done=1.0 (stale v6 evidence) ≠ page 0/14.

VERDICT: FAIL
