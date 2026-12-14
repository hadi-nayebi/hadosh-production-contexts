# Fresh check v16: Unit 4 storyboard v7 rebuild (independent second checker, 2026-12-13 22:39 EST)

PDF: unit-04-storyboard-v7.pdf, sha256 `07c759936ab0b693651853eeee5d14318797a8faa58db8706600f45bd5f6bbaa`, 29 pages (image-only).
Evidence crops: ~/workspace/section-zero/polish/work/u4v7/fresh2/ (abbreviated F/ below). Nothing was edited except this file and fresh_status_v7.json.

## 1. P7 green coracle ray / teal fan / orange ray: CONFIRMED
Pixel stats, 1280×720. Green mask = ground-truth pixels with g>100, g>r+60, g>b+35, in y 37–479.
- **P7 green ray (1732 px):**
  - frame (29,117,67), v6 (31,116,66), v7 (30,116,66). The green is back.
  - Only 23 of those pixels changed v6→v7 (>12 levels).
  - Crop: F/arrow_cmp_p07.png (frame | v6 | v7). The vertical ray down to 'coracle' is visibly green again, distinct from the teal fan.
- **P7 teal fan (changed px median):** frame (29,72,75), v6 (38,102,86), v7 (30,76,75). Matches the frame.
- **P8 / P9 teal fan:**
  - P8: frame (37,73,75), v7 (36,78,77).
  - P9: frame (37,74,76), v7 (36,78,78).
  - Matches the frame. Crops: F/arrow_cmp_p08.png, F/arrow_cmp_p09.png.
- **Orange speedboat ray:** 0 orange pixels changed outside the plate box (x150–650, y440–580) on P7, P8 and P9.
  - The only orange-mask changes are inside the plate fix area (x175–230, y480–511 on P8/P9).

## 2. Page 1 header: no overlapping text: OFF (minor, still crammed)
Crops: F/hi-01.png (150 dpi), F/x-01.png (300 dpi), F/p1_header_left.png, F/p1_touch_zoom.png.
- Fixed:
  - The STAMPED line no longer collides with the NARRATION GATE line. The right-column green line spans rows 411–436 at 300 dpi; the left green line spans 432–466 and ends at x≈1520 while the right column starts at x≈2020.
  - The PANELS line now clears the gold box border: blue rows 497–523, border 534–540, an 11 px gap.
- Still wrong: the left green "STAMPED 02:46 (v4) · v7: tag whole, arrows teal, narration added" line (rows 432–466) runs into the blue "80% GATE (actual visuals…)" line below it (rows 464–491).
  - The bands overlap by 3 rows, and the descenders of "(v4)" and "tag" touch the tops of "visuals," / "Hadi 00:23" (1 px contact even after 2 px dilation, x≈581, y≈464).
  - You can still read it at page size, but the lines touch, which is the same crammed-header class v15 flagged, now one line lower.
  - Fix: add about 6–8 px of leading before the 80% GATE line.
- Everything else on page 1 (checklist, What changed, What's left, transcript column) is clean, with no clipping.

## 3. Page 1 subtitle matches checklist: CONFIRMED
- The subtitle reads "left: fresh check v7 + Hadi 1%", under Consolidated: 85%.
- The checklist shows ✗ Fresh panel check 0/14 and ✗ Hadi approval 0/1, with everything else full.
- 85 = 100 − 14 − 1. "What's left to 99%" lists [fresh] + Hadi's last 1%. Consistent.

## 4. consolidation_v7.json vs page: CONFIRMED
- The file's fresh_check item is `done: 0.0`, evidence "read at build from fresh_status_v7.json…". The page shows 0/14. They agree.
- After this check, fresh_status_v7.json says done 0.0 (v16 FAIL), so a rebuild should keep 0/14.

## 5. P11 'left to right': CONFIRMED
`grep -i "left to right" VISUAL_NARRATION_v7.md` finds no match (exit 1).

## 6. Regressions
- **Plates P8–P11, P13–P17: CONFIRMED.** Crop: F/plates_v7_p08-p17.png (x150–650, y440–580 of each v7 panel).
  - 'houseboat' and 'cutter' are both whole and readable on all 9 panels, separated by a gap, no overlap.
  - Cream on P8/P9, light-green on P10+.
  - The PDF embeds the fixed art (F/pdf_p4_P7.png shows P9 with the whole 'houseboat').
- **Balloons: CONFIRMED.** `transcript_check_u04_v7.py`: 13 beats, drawn panels 18, mismatches 0.
- **Narration gate: CONFIRMED.** `visual_gate.py --narration … 99`: pass True, story 1146 words, why 1451 words, panels_described 18/18, fails [].
- **Narration-page layout: OFF.** Running headers and H1 titles run past the right page edge and are cut off mid-word:
  - p17–p18 VISUAL STORY: "…shown in the panels; TARGET = fix the fi" / "…; TARGET" (F/n-17.png, F/header_cut_p17.png).
  - p7–p12 "Written description: … (existing video; NEW VISUAL panels name what the film s" and the live film check pages (F/n-07.png, F/header_cut_p07.png).
  - Automatic scan of the top 10% at the rightmost 6 px finds ink on p7, 8, 9, 10, 11, 12, 17, 18.
  - WHY IT WORKS (p19) and panel-by-panel (p20–p25) are clean: no cut-off or overlapping text, each still beside its text (F/n-19.png, F/n-20.png, F/contact_29.png).
  - Fix: wrap or shorten the page titles.

## Summary
CONFIRMED:
- 1: P7 green restored; teal fan matches the frame; orange untouched.
- 3: subtitle.
- 4: JSON vs page.
- 5: P11.
- Plates, balloons and gate.

OFF:
1. Page 1 header still touches: the STAMPED green line's descenders overlap the 80% GATE blue line (3 px band overlap at 300 dpi, 1 px contact). The previous collisions are fixed.
2. Clipped titles: the running header and H1 run off the right edge on p7–p12 and on the new VISUAL STORY pages p17–p18 ("TARGET = fix the fi…").

VERDICT: FAIL
