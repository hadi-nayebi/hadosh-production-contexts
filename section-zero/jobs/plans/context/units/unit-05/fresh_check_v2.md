# Unit 5 storyboard — fresh re-check v2 (after fixes)

Method: I compared every panel side by side: COMIC `out/lettered/pNN.jpg` (1606×903) against NOCAP `groundtruth/v1/nocap_p/pNN.jpg` (1280×720, scaled to match). FRAME `groundtruth/v1/pNN.jpg` was used for the caption words. I zoomed into P01, P10–P14, P18 and P19, and brightened P10, P14, P21, P26 and P27 ×4 to compare the haze. Coordinates below are on a 900-wide scale.

Balloon text: all 27 panels match `desc_v1.json` word for word, punctuation included. P05 has no balloon, which is correct (silent). P17's split joins with "…" into the exact line. No panel has more than 2 balloons, and none is clipped by the panel edge.

| Panel | Verdict | Issues |
|---|---|---|
| 01 | OK | The balloon has moved to the right (x≈445–890, y≈308–428). It now sits over the blurred window and the empty back-right tray surface. It is clear of the stem, the tags and the 13 rays, and it is no longer clipped: the right scallops are complete. Note: it hides a short stretch of the tray's back rim line on the right. That is tray surface, not an object, so it is not counted. Content matches FRAME. |
| 02 | OK | Black card, balloon top-left. |
| 03 | OK | Black card. |
| 04 | OK | Black card. |
| 05 | OK | Black card, no balloon (silent B049.1). |
| 06 | OK | Dark void with soft haze that matches NOCAP. The earlier hard-oval posterization is gone. |
| 07 | OK | Same as 06. |
| 08 | OK | Black card. |
| 09 | OK | Black card, 2 balloons. |
| 10 | OFF | content: the hard olive disc and the light band/rectangle are gone, and the soft glow at the crossing matches the FRAME. But a small residue of the old disc is still there: a faint grey crescent with a dark shadow at ≈(339,153), just above the pink arrow tip. Its luminance is ~55 against ~10 for the background, and it shows as a speck at normal size. NOCAP has nothing there (max 15). |
| 11 | OFF | content: the same crescent residue at ≈(339,153). Everything else matches: 13 arrows and the soft glow at the crossing. |
| 12 | OFF | content: the same crescent residue. The soft glow is correctly up-left of the crossing. |
| 13 | OFF | content: the same crescent residue (luminance ~51 against NOCAP ~13). The soft halfway glow matches. |
| 14 | OFF | content: the far glow is now soft and in the right place (fixed). However, a hard, light crescent edge with a dark shadow sits on its lower-right rim, left over from the old disc. The FRAME glow is a plain soft blob. Balloons OK. |
| 15 | OK | Black card. |
| 16 | OK | 13 shafts from the far-left origin dot, cyan wireframe boat row, faint top-left glow. 2 balloons sit in empty space, clear of the boats, the origin dot and the shafts. |
| 17 | OK | Same picture as 16 (expected). The split balloon with "…" is clear of the content. |
| 18 | OK | Content matches. The balloon bottom is just above the top shaft without touching it (checked zoomed). |
| 19 | OK | Content matches (6 boats including the coracle). The balloon is clear of the shafts (zoomed). |
| 20 | OK | Content matches (longship, cabin boat, coracle, sailboat, tug, hull). The balloon is clear. |
| 21 | OK | Void, soft haze. |
| 22 | OK | Void, 2 balloons. |
| 23 | OK | Void, 2 balloons. |
| 24 | OK | Void, 1 balloon. |
| 25 | OK | Void, 2 stacked balloons. |
| 26 | OK | The inset rectangle is gone; the brightened haze matches NOCAP. 13 arrows, white origin dot, no glow (same as FRAME). The balloon is clear. |
| 27 | OK | The inset rectangle is gone. The fan and the soft yellow glow match the FRAME. The balloon is clear of the pink arrow. |

## Previous OFF items
- P01 balloon covering the stem bottom and tray middle, and clipped at the panel edge: **fixed**. It is moved right and fully inside the panel. Minor note: it now hides part of the back-right tray rim line.
- P10–P13 invented hard olive disc: **mostly fixed, not fully**. The disc is removed, but a faint crescent of it (~10 px at 900 width) remains at ≈(339,153).
- P10–P14 light horizontal band and inset rectangle: **fixed** (the brightened panels match the NOCAP haze).
- P14 disc that should be a faint soft glow: **mostly fixed**. The glow is soft now, but a hard crescent highlight and shadow remain on its lower-right edge.
- P26/P27 inset rectangle: **fixed**.
- Look note, void haze posterized into hard ovals: **fixed**. The haze in 06/07/21–25 and the fans matches NOCAP at ×4 brightness.

Fix implied: in the shared P10–P14 arrow drawing, erase the crescent residue at ≈(330–352, 140–162) on the 900 scale (≈590–630, 250–290 at 1606×903) down to the plain void. In P14, take the far glow straight from its own frame, with no crescent edge.

CONFIRMED 22/27 (content issues 5, balloon issues 0, look issues 0)
