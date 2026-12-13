# Unit 3 storyboard v1: fresh-worker panel check

Checked 2026-12-12 ~21:45 EST by a fresh worker that did not build the panels. For each panel I put the frame and the comic panel side by side at 800 px, and zoomed crops of the same regions at 1.3–3× (made with PIL, kept in ~/workspace/scratch/u03check/ only). I checked rim colour by pixel sampling.
Inputs: groundtruth/v1/p01–p31.jpg, groundtruth/v1/INDEX.csv, panels_v1/p01–p31.jpg (all 1280×720). Reference bar: ../unit-02/fresh_check_v1.md.

**Reuse check.** The panels are byte-identical (same md5) in these groups: p07=p08, p14=p15, p21=p22=p23, p24=p25, p26=p27=p28. Frame diffs measured with a grey threshold of 24: 7→8 0.00 %, 14→15 1.18 %, 21→22/23 0.43 %, 24→25 0.40 %, 26→27/28 0.10 %. Even so, two of those groups are **not** content-identical. The changed pixels are thin lines and small rings, so the percentage stays low:
- **p22/p23 frames:** the green highlight is a long bar from the canoe tip through the origin to the hovercraft dot. The kayak arrow is back to plain brown. In the p21 frame, the green wedge is on kayak + canoe.
- **p27/p28 frames:** the open end-rings at the speedboat/houseboat arrow tips are gone, and the two arrows are thinner. The p26 frame has those rings.

A threshold under ~1 % cannot prove a reuse is safe when the difference is a highlight.

**Systematic look issue (every panel).** Frame tray: one pale sage rim, one darker inner lip, then the floor. Panel tray, all 31 panels: a heavy black outer outline, the pale rim, a thick dark-teal band, a black line, and then a **second** rounded inner bevel/lip with scuff dashes. That is one extra band, the same issue that made unit-02 p02/p15 OFF. The panels also share these look issues:
- grid lines are saturated teal instead of the frame's faint grey-green
- every boat has a white die-cut sticker outline
- shadows are dark ovals, often hatched
- the table wood grain has heavy black strokes, which read as planks in p24/p25/p31
- the key card's key is filled solid gold, where the frame has a pale-fill outlined key (same shape)

These are listed once here and not repeated in every row.

## Comic panel vs frame

| panel | verdict | content issues | look issues |
|---|---|---|---|
| p01 | OFF (look) | None. "c. 1600", canoe/yacht/galleon, the guide, "[8]", book and key card all match. | Systematic rim (extra inner band, scuffs). The slider knob is mint-tinted; the frame's is cream. |
| p02 | OFF (content + look) | The slider knob at the galleon stop is **teal**; frame: cream. The pad under the window is **teal**; frame: tan. "[8, −5]" is correct (8 dark, −5 brown). | Systematic rim. The guide has heavy black grain strokes. |
| p03 | OFF (content + look) | The yacht's gold portholes are replaced by scribbled pseudo-text marks along the hull. An invented "oo"/glyph fixture sits on the top deck. "[8, −5]" is correct. | Systematic rim. The yacht hull is darker green. |
| p04 | OFF (look) | None. Galleon, the brown arc to "Size" and the axis line match. | Systematic rim. Grid is strongly teal. The galleon shadow is a dark oval. |
| p05 | OFF (look) | None. The dashed vertical through the galleon and "Size" match. | Systematic rim. Grid is teal. |
| p06 | OFF (look) | None. "Longer history", "More recent designs", "Size", the galleon top-right and the dashed drop all match. | Systematic rim. The galleon has a white sticker outline. |
| p07 | OFF (content + look) | Yacht: portholes become scribble marks, and an invented "D"-like glyph sits on the top deck. | Systematic rim. Hull is dark green. Big shadow oval. |
| p08 | OFF (content + look) | Same panel as p07 (frame identical, 0.00 %), so the same yacht pseudo-text. | Same as p07. |
| p09 | OFF (content + look) | Yacht pseudo-text marks and deck glyph. Runabout and dashed line positions match. | Systematic rim. Runabout shadow oval. |
| p10 | OFF (content + look) | **Invented arrowheads.** The vertical galleon→yacht line ends in a down-arrowhead and the horizontal runabout→yacht line ends in a right-arrowhead. In the frame both are plain solid lines ending at pin dots. Yacht pseudo-text. | Systematic rim. Dark galleon shadow. |
| p11 | OFF (content + look) | Yacht pseudo-text/deck glyph. Origin dot and dashed lines match. | Systematic rim. |
| p12 | OFF (content + look) | Component lines are recoloured. The vertical line from the origin up to galleon height is **dark/black**; frame: brown-orange. The horizontal segment from the origin to the yacht's x is **black**; frame: red-orange. Yacht pseudo-text. | Systematic rim. Hatched shadows. |
| p13 | OFF (content + look) | Yacht: porthole scribbles and an "IAS"-like glyph on the top deck. | Systematic rim, plus a dashed inner border along the top of the tray floor. |
| p14 | OFF (content + look) | **Invented hatch strokes** under the kayak and canoe read as speed/motion lines. Yacht pseudo-text. | Systematic rim. The galleon shadow is hatched. |
| p15 | OFF (content + look) | Same panel as p14, so the same issues (frame 1.18 % diff, content same). | Same as p14. |
| p16 | OFF (content + look) | Yacht deck glyph. Faded arrows (galleon/yacht/runabout) and bold canoe/kayak arrows match. | Systematic rim. |
| p17 | OFF (content) | **Emphasis wrong.** The galleon and runabout arrows are drawn as solid, outlined, full-strength tan arrows. In the frame they are faint ghosts; only the canoe, kayak and yacht arrows are solid. | Systematic rim. Kayak is dark green. |
| p18 | OFF (content) | The Size-axis highlight line is **teal**; frame: **brown**. The "«" chevron by the kayak/canoe drops is **teal**; frame: **orange-red**. An **invented second "«"** sits on the bottom dashed line near x≈1225; there is none in the frame. | Systematic rim. |
| p19 | OFF (content + look) | Yacht: an invented "601"-like glyph on the top deck. The ellipse around kayak+canoe, the dotted drops and the brown segment match. | Systematic rim. Kayak recoloured solid dark green (frame: teal with pale stripes). Grey shadow ovals. |
| p20 | OFF (look) | None. All 7 tags are spelled right and in place: coracle, kayak, canoe, longship, galleon, runabout, yacht. | Systematic rim. Tags have a heavy black outline. |
| p21 | OFF (content) | **Invented highlight:** the "hovercraft" tag is filled green. In the frame it is a plain cream tag. The kayak+canoe green wedge matches. All 12 tags are spelled right. | Systematic rim. |
| p22 | OFF (content) | **Wrong highlight** (reused p21 panel). The frame shows one green bar from the canoe through the origin to the hovercraft dot, with the kayak arrow plain. The panel shows the kayak+canoe wedge and a green hovercraft tag. | Systematic rim. |
| p23 | OFF (content) | Same as p22 (the frame is the same as p22). | Systematic rim. |
| p24 | OFF (look) | None. The inset thumbnail top-left, all 12 tags and the arrows match. | Systematic rim. Plank-like black strokes in the table. |
| p25 | OFF (look) | None (same as p24; frame 0.40 %). | Same as p24. |
| p26 | OFF (look) | None. "speedboat" orange, "houseboat" mint, the red and teal arrows with open end-rings all match. | Systematic rim. |
| p27 | OFF (content) | **Invented end-rings** at the two arrow tips (reused p26 panel). The p27 frame has no rings and thinner, separated arrows. | Systematic rim. |
| p28 | OFF (content) | Same as p27 (frame 0.10 % from p27, no rings). | Systematic rim. |
| p29 | OFF (content) | **Wrong arrow.** The panel adds a red arrow pointing up-right from the origin toward "Size". In the frame the red (speedboat) arrow points **down-right**, ending at the dashed line by the houseboat dot. The raised "speedboat" tag and the teal arrow to "houseboat" match. | Systematic rim. |
| p30 | OFF (content) | The frame content is p28's state, so the invented end-rings carry over from the p26/p28 panel. The **proposed shimmer** rising from "speedboat" is present, warm and subtle, as intended; it is not counted against the panel. | Systematic rim. |
| p31 | OFF (content + look) | **Invented background:** the far table/wall is redrawn as vertical wooden planks with black seams. The frame shows a continuous dark wood surface beyond the table edge. "[6, 2]", "History", "Size", the rowboat, hovercraft and the two origin lines are all present. | Systematic rim. The teal origin line reads near-black. Sticker outlines on both boats. |

## Totals

- **0 CONFIRMED / 31 OFF.** MISSING: 0/31. Every frame object and word is present, and all on-screen words are spelled correctly: Longer history, More recent designs, Size, History, c. 1600, [8], [8, −5], [6, 2], coracle, kayak, canoe, longship, trireme, carrack, galleon, runabout, speedboat, houseboat, hovercraft, yacht.
- **Content OFF: 23.**
  - **Yacht pseudo-text/glyphs:** p03, p07, p08, p09, p10, p11, p12, p13, p14, p15, p16, p19.
  - **Wrong or invented highlights and colours:**
    - p02 (teal knob/pad)
    - p12 (black component lines)
    - p17 (ghost arrows drawn solid)
    - p18 (teal axis and «, extra «)
    - p21 (green hovercraft tag)
    - p22, p23 (wrong green bar)
    - p27, p28, p30 (end-rings)
  - **Invented objects or wrong geometry:**
    - p10 (arrowheads)
    - p14, p15 (motion hatch)
    - p29 (red arrow direction)
    - p31 (plank wall)
- **Look-only OFF: 8.** p01, p04, p05, p06, p20, p24, p25, p26. These panels would be CONFIRMED once the systematic rim is fixed.
- **Method note:** the "≤1.1 % pixels differ" reuse rule passed p22/p23 and p27/p28 although their highlights differ. Reuse needs a highlight/colour diff, not a pixel-share threshold.

## Fix list for v2

**Global (all 31):** redraw the tray rim as in the frame: one pale sage rim, one darker inner lip, no black outer outline, no second inner bevel, no scuff dashes. Keep the grid faint grey-green. Drop the white sticker outlines and the hatched/dark oval shadows. Keep the key pale-filled with an outline. Clearing the rim alone turns p01, p04, p05, p06, p20, p24, p25 and p26 CONFIRMED.

- **p02:** the slider knob is cream and the window pad is tan, as in p01's frame. Remove the black grain strokes on the guide.
- **p03, p07, p08, p09, p11, p13, p16, p19:** the yacht hull is teal with a row of small gold dot portholes. The top deck carries only the small white rail fixture. Remove every scribble and letter-like glyph.
- **p10:** remove both arrowheads. The lines end at the pin dots. Also fix the yacht as above.
- **p12:** recolour the vertical origin→galleon-height line brown-orange and the origin→yacht-x horizontal segment red-orange. Also fix the yacht.
- **p14 (and p15):** remove the hatch strokes under the kayak and canoe. Use soft shadows only, and fix the yacht. Re-make p15 from p14 after the fix.
- **p17:** the galleon and runabout arrows become faint translucent ghosts with no outline. Only the canoe, kayak and yacht arrows stay solid.
- **p18:** recolour the Size-axis line brown and the "«" by the canoe/kayak drops orange-red. Delete the second "«" on the bottom dashed line.
- **p21:** the "hovercraft" tag goes back to plain cream.
- **p22, p23:** make a new panel from the p22 frame. Draw one green bar from the canoe tip through the origin to the hovercraft dot. The kayak arrow stays plain brown. All tags plain cream; none highlighted. Do not reuse p21.
- **p27, p28:** make a new panel from the p27 frame. Same as the p26 panel but with no end-rings, and thinner, slightly separated red/teal arrows.
- **p29:** delete the up-right red arrow. Draw the red speedboat arrow from the origin **down-right** to the dashed line by the houseboat dot, as in the frame.
- **p30:** rebuild on the fixed p28 panel (no rings) and keep the same subtle shimmer.
- **p31:** replace the plank wall with the frame's continuous dark wood surface beyond the table edge. Colour the second origin line teal-green, not near-black.
