# Unit 5 storyboard v3-draft: fresh check v4 (independent checker, 2026-12-13 03:02 EST)

Checked by: an independent fresh-checker subagent. I made none of these panels. I edited no file except this one and committed nothing.

Sources read:
- `out/unit-05-storyboard-v3-draft.pdf`, pages 2–8 rendered at 100 and 200 dpi.
- `panels_v3/p01–p27.jpg` at 1280×720. I zoomed crops with PIL and counted arrowheads by hand.
- `out/lettered/p*.jpg`, diffed against the raw panels to measure balloon gaps.
- `TRANSCRIPT_LOCKED.md`, `desc_v3.json` and `fresh_check_v3.md`.
- For P1: `unit-04/groundtruth/v4/cut_304.6.jpg` and `unit-04/panels_v4/p18.jpg`.

Note on P1: it was replaced after this check started. It is judged from `panels_v3/p01.jpg` against its new intent: a NEW VISUAL hinge showing the pushed-in retro computer. That makes 18 new panels and 9 frame panels, not 17 and 10.

All coordinates are in raw 1280×720 panel pixels.

## All 27 panels

| Panel | Beat | Verdict | Reason | Fix needed |
|---|---|---|---|---|
| P1 | B048 | CONFIRMED | NEW VISUAL hinge. It matches cut_304.6 in comic style, in the same hatch look as U4 p18: cream retro computer pushed in, with the dark screen filling the frame (inner screen ≈x230–925, y190–600), cream bezel, 5 vent slits (x≈995–1090, y≈250–370), two orange knobs (x≈985–1070, y≈510–665), wood casing on the right and zoom streaks at the edges. There is exactly ONE glowing dot, at (553,403), about 22 px left of the screen centre. No text, no arrows. | None for the picture. The two test balloons sit 3 px from the inner bezel (see Balloons). |
| P2 | B049 | CONFIRMED | Cream-bordered tray photo, tilted in the void: handwritten History/Size, rowing boat and teal boat, [6, 2] tag. Unchanged since v3, when it was confirmed. | None. |
| P3 | B049 | OFF | Improved: the 13 rays from one origin (683,490) now match P4's set, and Size/History are plain pencil axes. Three faults remain. (1) The rowing boat (x≈520–675, y≈525–580) is not at a tip. The orange and green down-rays run behind it and end at (605,632)/(625,630), and the nearest tip, green (620,518), is above the boat. (2) The orange right-ray has no visible head: its shaft stops at about (886,507), at the teal boat's left edge, and there is a teal smear above that boat (x≈900–960, y≈500). (3) Regeneration artifacts: a white ghost halo under the teal boat (x≈870–900, y≈580–600), a stair-step kink in the Size axis line (x≈690–1190, y≈495–505), and broken stub segments on the grid (e.g. (410,300), (880,345)). | Put the rowing boat at a real tip (e.g. the orange or green down-tip) with no shafts running through it. Give the orange right-ray its head, with the teal boat at that tip. Clean up the smear, halo, axis kink and grid stubs. |
| P4 | B049 | CONFIRMED | Counted 13 arrows from one origin (640,358) over a ghost tray rectangle. Directions match P3/P5. The hatched heads are still a bit heavier than the film's (cosmetic). | Optional: soften the head hatching. |
| P5 | B049.1 | CONFIRMED | Counted 13 arrows from ONE glowing origin (640,260), lifted above the tray, with a dashed drop-line to the tray. The tray is greyed and faded, with no wood or boats. It reads as the whole fan lifting as one body. | None. (Optional: a little more camera tilt would sell "toward 3D".) |
| P6 | B050 | CONFIRMED | Counted 13 arrows from one origin (560,440), lying on a receding (tilted) plane. The white "speed" axis has a head and a label and rises straight up, with a right-angle mark at its foot, so it reads as perpendicular to the plane. The halos and ghost arrows are gone. Minor: the short white word-arrow (tip 552,362) sits close beside the axis. | Optional: move the short white arrow a little away from the axis. |
| P7 | B050 | OFF | 13-arrow rule broken: only **11** arrows. Counted 5 above the plane (pink, teal, white-vertical, blue, lavender) and 6 below (lavender, two greens, orange, orange-right, yellow). The grey vertical line from (640,360) down to the frame edge is an axis, not a word-arrow. P6 just before shows 13. The stray long white line is fixed; only a short tick at the origin remains, x≈620–660, y≈358. | Draw 13 word-arrows (the same 13 as P6 with speed added), each with a drop-line, plus the axis. |
| P8 | B051 | CONFIRMED | Counted 13 arrows from one origin (640,420) and 13 pale-cyan wireframe boats, each at a tip (sitting on or just past its head). Minor clutter: the sailboat and tug overlap at the right (x≈880–1005, y≈460–510), and the cruiser and sailboat overlap at the bottom (x≈500–590, y≈620–675). | Optional: separate the two overlapping pairs. |
| P9 | B051 | CONFIRMED | Counted 13 arrows and 13 tip boats. There are three faint dashed labelled axes (speed, history, size) through the origin (640,470), and the view is turned. | None. (The bottom boat pairs overlap again, x≈565–720, y≈545–665; optional.) |
| P10 | B052 | OK | Film frame: head-on 13-fan around the yellow origin glow. | None. |
| P11 | B052 | OK | Film frame (338.3 s), 1 s after P10. Note: it is nearly identical to P10 and P12 (mean pixel difference 0.3–0.6 of 255), so the recede is barely visible across the three panels. They are separate frames, not repeated images. | Optional: pick frames further apart to show the drift. |
| P12 | B052.1 | OK | Film frame (339.0 s) borrowed for "Look closer"; same near-identity note as P11. | As above. |
| P13 | B052.1 | CONFIRMED | Counted 13 heads, at tips only; shafts run off-frame left toward a far origin, and the old fan is gone. The faint ring at (840,380) marks the old crossing point near the tips (with fixed tips and a moved origin, no shaft passes through it, which is geometrically right). | None. |
| P14 | B052.1 | CONFIRMED | ONE origin dot (110,395). In the zoom, all 13 shafts converge on it and run to 13 heads at the right (x≈1037–1152), heads at the tips only. The old-crossing ring is at (1100,380) and the dotted circle is gone. Minor: the orange and green heads overlap at (1072–1082,464) and read as one. | Optional: separate those two heads by a few px. |
| P15 | B053 | CONFIRMED | Pure side view from the far origin dot (140,597). Shafts run together and splay at the tips; 7 heads are visible (the rest overlap in side view; the film's own side view in P16 shows 8). | None. |
| P16 | B053.1 | OK | Borrowed B054 film frame: straight side view with the boat row. | None. |
| P17 | B053.1 | CONFIRMED | 13 faint shafts arrive exactly parallel from the left and curve steeply into ONE local origin (790,467). From it, a forward-facing bunch of 13 arrows opens to the right (heads x≈983–1085): no U-turns and no second dot on the arrows. The faint olive glow at the top-left (48,20) is the film's own background; it appears in P16/P18 too. Minor: a faint compositing seam on the lower parallel shafts at x≈495, y≈475–512, where the lines jump. | Optional: smooth the seam at x≈495. |
| P18 | B053.1 | OK | Borrowed B054 film frame. | None. |
| P19 | B054 | OK | Film frame: B054 side view. | None. |
| P20 | B054 | OK | Film frame: held side view. | None. |
| P21 | B055 | CONFIRMED | Side bundle from the far origin, with a thicker warm-white middle arrow = average; heads at the tips. 7 coloured shafts + the average are visible in side view (overlap, same as the film). | None. |
| P22 | B055 | CONFIRMED | Coloured arrows dimmed; the bright middle arrow carries an enlarged "boatness" tag that is legible at page scale. | None. |
| P23 | B055 | CONFIRMED | Chalk note "made-up word" with a curved arrow to the "boatness" tag. Spelling is right. At 100 dpi the note is small (about 6 px letters) but readable at 200 dpi. | Optional: enlarge the note about 1.5×. |
| P24 | B055 | CONFIRMED | Split tags "boat" + "ness". "ness" glows in BOTH words: kindness has "kind" at peak 205 and "ness" at 250; darkness has "dark" at 185 and "ness" at 251. The split is visible at page scale. | None. |
| P25 | B055 | CONFIRMED | Whole "boatness" tag. Six distinct boat kinds run in a row along the bright arrow (three-masted ship, sailboat, cabin cruiser, galley, canoe, small tug; x≈255–935, y≈330–385), readable at page scale. Minor: they ride about 40 px above the bright shaft (y≈410), over the teal and pink shafts. | Optional: lower the row closer to the bright arrow. |
| P26 | B056 | OK | Film frame: head-on 13-fan. Nearly identical to P27 (difference 0.6), because the film holds still. | None for the board (the missing look-back move is a film gap, already noted in the desc). |
| P27 | B056 | OK | Film frame: held fan. | None. |

## Balloons

Balloon positions were measured by diffing `out/lettered/` against the raw panels. Gap = distance to the nearest drawn pixel (luminance >40) outside the balloon. P1 uses the two test boxes from the update.

| Panel | Balloon | Note |
|---|---|---|
| P1 | TOUCHING | Box 1 (x230–832, y194–295) is 3 px from the inner bezel edge at its top (831,191) and its left (x≈227); 296 bright px lie within 6 px. Box 2 (x281–870, y475–568) is 3 px from the bezel's lower-left inner corner (282,571); 35 px lie within 6 px. Neither touches the dot (108 px and 72 px clear), the knobs or the vents (≥115 px clear). Fix: move box 1 about 8 px down and right, and box 2 about 8 px up or right, or shrink each by about 8 px. Text is the Unit 4 hinge line, split ✓. |
| P2 | CLEAR | 12 px from the photo's border. Text ✓. |
| P3 | CLEAR | 11 px from the tray's rim. The split "…two numbers… / …one for size and one for history." keeps the locked words ✓. |
| P4 | CLEAR | 72 px. ✓ |
| P5 | CLEAR | Silent beat, no balloon. ✓ |
| P6 | CLEAR | 15 px. ✓ |
| P7 | CLEAR | 13 px (the right balloon is nearest the lavender head). Split above… / …the plane ✓; left-to-right order ✓. |
| P8 | CLEAR | 14 px. ✓ |
| P9 | CLEAR | 21 px. ✓ (two balloons, left to right) |
| P10 | CLEAR | 76 px. ✓ |
| P11 | CLEAR | 68 px. ✓ |
| P12 | CLEAR | 187 px. ✓ |
| P13 | CLEAR | 32 px from the teal shaft. ✓ |
| P14 | CLEAR | 167 px. ✓ |
| P15 | CLEAR | 210 px. ✓ |
| P16 | CLEAR | 45 px from the boat row and the shafts. Top-then-bottom order ✓. |
| P17 | CLEAR | 13 px from the boat row; the faint shafts start at y≈425, ≥17 px below the balloon's bottom at y408. ✓ |
| P18 | CLEAR | 65 px. ✓ |
| P19 | CLEAR | Exactly 6 px from the top shaft near the tips (831,383). Borderline; nudge it about 4 px up. ✓ |
| P20 | CLEAR | 42 px. ✓ |
| P21 | CLEAR | 222 px. ✓ |
| P22 | CLEAR | 114 px. ✓ |
| P23 | CLEAR | 172 px. ✓ |
| P24 | CLEAR | 31 px from "kindness". ✓ |
| P25 | CLEAR | 99 px. ✓ |
| P26 | CLEAR | 52 px. ✓ |
| P27 | CLEAR | 50 px. ✓ |

Every balloon's text matches the locked transcript line for its beat, split into at most 2 balloons, with natural reading order. P1 carries Unit 4's B048 hinge line. No two panel images are byte-identical. P10/P11/P12 and P26/P27 are near-identical film frames (see notes).

Layout note, outside the panels: on PDF pages 2, 4, 5 and 7, the left panel's long caption runs into the right panel's caption ("…not yet in filmP4"). Shorten the captions or wrap them.

## Summary
- New visual panels: **16 CONFIRMED / 18**: P1, P2, P4, P5, P6, P8, P9, P13, P14, P15, P17, P21, P22, P23, P24, P25.
- New panels OFF: **2**.
  - P3: rowing boat not at a tip, orange ray has no head, regeneration artifacts.
  - P7: only 11 arrows, not 13.
- Frame panels: **9 OK / 9**: P10, P11, P12, P16, P18, P19, P20, P26, P27. P1 moved to new visuals.
- Balloons: **26 CLEAR / 27**.
  - TOUCHING: P1, both test boxes 3 px from the inner bezel.
  - Borderline: P19 at 6 px.
- Arrow counts:
  - P3 13, P4 13, P5 13, P6 13, P7 **11**, P8 13 (+13 boats), P9 13 (+13 boats), P13 13, P14 13, P17 13 in + 13 out.
  - Side views show 7–8 visible heads, the same overlap as the film.
