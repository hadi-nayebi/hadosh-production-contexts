# Unit 2 panels_v2 — fresh faithfulness check

Checker: fresh worker (subagent) 2026-12-12 (did not make these images)

Inputs:
- Mapping: `desc_v2.json` → `panels` (26 entries; panel → img)
- Ground truth: `groundtruth/v1/<img>` (p20a.jpg, p21a.jpg from `groundtruth/v2/`)
- Comic panels: `panels_v2/<img>`
- `TRANSCRIPT_v1.md` context only (wording not judged)
- Method: each pair viewed full-frame side by side, plus full-res zoom crops on labels, tray corners and guide marker (crops in /tmp/fc2, scratch only). Comic styling (ink lines, cel shading, small tint changes) is accepted. Only scene content was judged.

| panel | img | verdict | note |
|---|---|---|---|
| 1 | p01.jpg | CONFIRMED | Book top-left, tray, computer and keyboard top-right all in place. The felt is a little lighter and speckled (style only). |
| 2 | p02.jpg | CONFIRMED | Canoe and label, line with ticks: all match. |
| 3 | p03.jpg | OFF | The "galleon" label text is damaged: the final "n" is smeared and ghosted (doubled or blurred, right side of the label, ~x 1030, y 385). Everything else matches. |
| 4 | p04.jpg | CONFIRMED | Arrow at 4 and teal "4" counter under the 4 both match. |
| 5 | p05.jpg | OFF | Tray redrawn. The thin dark-green inner stripe is replaced by a black double inset line, with hatch marks added in the corners, and the felt is cream with brown speckles. Inconsistent with the frame and with the other panels. Objects, labels and "4" counter are correct. |
| 6 | p06.jpg | CONFIRMED | Bare line with 2, 4, 8. |
| 7 | p07.jpg | CONFIRMED | Same as P6 (as in the frame). |
| 8 | p08.jpg | CONFIRMED | Rule 0→4, hinge at 4, arm angled up to about 8, matching the frame. |
| 9 | p09.jpg | CONFIRMED | Straight rule 0→8 with the hinge at 4; yacht and galleon match. |
| 10 | p10.jpg | OFF | Tray redrawn with a heavy black and grey hatched inner wall band and cream speckled felt. This invented band is clearly visible all round. The mid-swap arrangement of canoe, yacht and galleon is correct. |
| 11 | p11.jpg | CONFIRMED | Galleon over 2, yacht over 4, canoe over 8; rule correct. |
| 12 | p12.jpg | OFF | Tray redrawn with an extra inset rectangle inside the felt (a second inner border plus a dotted halftone band) and the dark-green stripe lost. The setting tool and "anything" label are correct. |
| 13 | p13.jpg | CONFIRMED | Content correct. Minor: the ink outline on the right edge of the "anything" label fades out, but the text is legible. |
| 14 | p14.jpg | OFF | Tray redrawn with a thick dark-green/grey inner wall band, corner hatching and cream speckled felt, so the felt area looks inset. Rule and numerals are correct. |
| 15 | p15.jpg | CONFIRMED | Empty tray. |
| 16 | p16.jpg | CONFIRMED | Size guide, three boats and labels, arrow at the right: all match. |
| 17 | p17.jpg | CONFIRMED | "c. 1600" tag and arrow position match. |
| 18 | p18.jpg | CONFIRMED | Two-way carriage marker under the galleon matches. |
| 19 | p19.jpg | CONFIRMED | Galleon label and marker slid left (marker ~x 600/900) match. |
| 20 | p20a.jpg | CONFIRMED | Marker right past the galleon tick, galleon label shifted right: matches. |
| 21 | p20.jpg | OFF | The galleon tick and carriage marker sit ~35 px too far right (frame marker ~x 957, comic ~x 992 at 1280 width), almost at the end of the line. In the frame the marker sits on the galleon tick at the same x as the canoe/yacht spacing. |
| 22 | p21a.jpg | CONFIRMED | Dark-green yacht tag with the tied "4" counter, marker on the galleon tick: match. |
| 23 | p22.jpg | OFF | Tray redrawn with a grey inner wall band, an inset border line and cream speckled felt. The size guide wood is noticeably darker brown than the frame's honey wood. The register keys and marker are correct. |
| 24 | p23.jpg | CONFIRMED | Leaf and key cards at the left, register, tag: all match (the leaf is a slightly darker green). |
| 25 | p24.jpg | CONFIRMED | Red ribbon under the "c. 1600" tag matches. |
| 26 | p25.jpg | CONFIRMED | "[8]" tag under the register matches. |

**CONFIRMED 19/26, OFF 7, MISSING 0**

## Fixes needed
1. **P3 (p03.jpg):** redraw the "galleon" label text cleanly; the final "n" is smeared or doubled.
2. **P21 (p20.jpg):** move the galleon tick and carriage marker left ~35 px (to ~x 957 at 1280 width) so the marker sits on the galleon tick as in the frame.
3. **Tray restyle, P5 (p05), P10 (p10), P12 (p12), P14 (p14), P23 (p22):** re-render the tray like the other 21 panels: sage rim plus a thin dark-green inner stripe, smooth grey-beige felt filling to the rim. Remove the invented inner wall bands, inset rectangles or dotted bands, corner hatching and brown speckles.
4. **P23 (p22.jpg):** also bring the size-guide wood back to the frame's lighter honey tone.
