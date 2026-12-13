# Unit 5 storyboard — fresh independent check v1
Checker: fresh subagent, 2026-12-12 ~23:30 EST. Compared out/lettered/pNN.jpg against groundtruth/v1/nocap_p/pNN.jpg (and pNN.jpg), with balloons checked against desc_v1.json and TRANSCRIPT_LOCKED.md. I viewed every panel side by side, and checked the dark panels again at 4–5× brightness (scratch files in /tmp/u5c).

Balloon text: all 27 panels match desc_v1.json word for word, punctuation included, and match the locked transcript line. P05 has no balloon, which is correct because B049.1 is silent. No panel has more than 2 balloons.

| Panel | Verdict | Issues |
|---|---|---|
| 01 | OFF | balloon: the wide balloon (y≈400–485 of 507) covers the lower end of the vertical axis stem under the houseboat/cutter tags and the middle of the tray. Its left scallops are also clipped by the panel edge. Content matches FRAME: 13 rays, all tags, houseboat + cutter green, tray, book, card. Look: nearly photographic with a few ink outlines (reused from Unit 4). |
| 02 | OK | Black card, balloon top-left. |
| 03 | OK | Black card. |
| 04 | OK | Black card. |
| 05 | OK | Black card, no balloon (silent). |
| 06 | OK | Void kept dark. Minor note (systemic, see below): the haze is posterized into hard-edged navy/teal ovals. |
| 07 | OK | Same as 06. |
| 08 | OK | Black card. |
| 09 | OK | Black card, 2 balloons, reading order L→R. |
| 10 | OFF | content: (a) an invented hard olive disc with a black halo up-left (≈x 343, y 148 of 900×507). At 337.2 s the FRAME glow sits on the arrow crossing; that up-left glow only exists at P14. (b) an invented horizontal light band across the panel (y≈290–370) with hard rectangle ends at x≈25/880, plus a faint inset rectangle border. The FRAME has only soft elliptical horizon haze. Arrows correct: 13, colours and directions match. The soft per-frame glow at the crossing is there. |
| 11 | OFF | content: same fixed up-left disc and invented band/rectangle as P10. The FRAME glow is still near the crossing. |
| 12 | OFF | content: same disc and band. The soft glow is correctly a bit up-left of the crossing, but the extra hard disc is not in the FRAME. |
| 13 | OFF | content: same disc and band. The FRAME glow is halfway up-left as a soft haze, with no disc at the far point. |
| 14 | OFF | content: the disc is in the right place, but it is drawn as an opaque disc with a dark ring, while the FRAME has a faint soft glow there. The invented band/rectangle is still present. Balloons OK. |
| 15 | OK | Black card. |
| 16 | OK | content matches: 13 shafts from the far-left origin, top boat row hollow cyan wireframes, same boats and positions, faint top-left glow. 2 balloons sit clear of the boats and arrows. Look: cel filter with ink outlines, reads as a light comic. |
| 17 | OK | Same picture as P16 (status not built, as expected). The balloon sits at the bottom, clear of the arrows. |
| 18 | OK | content matches the 349.6 s boat row. The balloon bottom is just above the top shaft without covering it (tight, a few px). |
| 19 | OK | content matches. The balloon is tight above the top shaft but does not cover it. |
| 20 | OK | content matches (sailboat, tug, coracle, etc. in place). |
| 21 | OK | Void (minor posterization note as 06). |
| 22 | OK | Void, 2 balloons. |
| 23 | OK | Void, 2 balloons. |
| 24 | OK | Void, 1 balloon. |
| 25 | OK | Void, 2 balloons. |
| 26 | OFF | content: an invented inset rectangle (a faint lighter panel with edges at x≈55–840, y≈30–470) is drawn behind the fan; the FRAME has no rectangle. Fan correct: 13 arrows, colours and directions match, white origin dot, no glow (matches the FRAME). The balloon is clear of the arrows. |
| 27 | OFF | content: the same invented inset rectangle as P26. Fan and soft yellow glow match the FRAME. Balloon OK. |

Systemic look note (not counted as OFF): in every void and side-view panel (06, 07, 16–25) the filter posterizes the soft navy haze into hard-edged, more saturated blue/teal ovals and darkens it. Mean RGB of the lower void is (3,5,11) vs the FRAME's (5,10,15). The top-right oval is just visible at normal brightness. It still reads as a dark void, but the soft haze is lost.

Fixes implied:
- P10–14: remove the fixed hard disc. Keep only the soft per-frame glow, and draw P14's far glow soft as in the FRAME. Remove the band/rectangle from the shared fan drawing, or re-derive it from the FRAME haze.
- P26–27: remove the inset rectangle.
- P01: move or shrink the balloon so it clears the axis stem and tray (for example, put it top-right over the window area clear of the tags).

CONFIRMED 19/27 (content issues 7, balloon issues 1, look issues 0)
