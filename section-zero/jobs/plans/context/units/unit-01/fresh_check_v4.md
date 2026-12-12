# Unit 1 — fresh independent panel check v4 (2026-12-12 ~13:50 EST)

Checker: fresh subagent, read-only. Compared groundtruth/v1/pNN.jpg (player frames) with comic_test/asp/pNN.jpg and desc_v2.json panels 1–14 (side-by-side + zoom crops of right wall, CRT, card, numbers, book, windows).

General notes (apply to the whole set):
- No comic image carries a speech balloon yet. Balloon text is checked only from desc `text`: all 14 lines read as the right narration for their beat, all ≤20 words (longest p03 = 15 words).
- CRT housing: in every frame the top/back shell is brown, with a cream bezel and base. Most comics draw the whole shell tan/beige (listed per panel below).
- Left wall: the frame is plaster everywhere. Several comics turn it into stone blockwork (listed per panel below).

| panel | verdict | issues |
|---|---|---|
| 1 (B001, 1.9 s) | OFF, desc MISSING | OFF: the comic draws the WORDS label on the open book in white; the frame has it green-tinted (centre-left, on the book). OFF: the CRT shell is tan, not brown (right). Desc MISSING: `moves` doesn't mention that WORDS is already visible rising off the book at frame_t 1.9 (the frame shows it). |
| 2 (B001, 4.0 s) | MISSING, OFF, NEW | MISSING: the four sailboat drawings on the right wall are blank frames in the comic (top right). OFF: the CRT shell is beige. OFF: the shelf jars are greener than the frame's blue-grey (back shelves). NEW: stone blockwork on the left wall by the window. |
| 3 (B002, 8.0 s) | MISSING, OFF | MISSING: the sailboat drawings on the right wall are blank (top right). OFF: the CRT shell is beige (right). |
| 4 (B003, 10.6 s) | CONFIRMED | WORDS, curl arrow, "1, 2, 3…", LLM, book and room all match the frame and desc. |
| 5 (B003, 12.3 s) | OFF, MISSING, NEW | OFF: the comic screen inverts LLM to dark letters on a pale-green screen; the frame shows light letters on a green screen (CRT, right). MISSING: the diagonal flash glare streak across the screen at the 12.31 peak. OFF: the CRT shell is beige. NEW: stone blockwork on the left wall. |
| 6 (B004, 15.9 s) | OFF, MISSING | OFF: the pencil mark on the card is a green, scribbly, hairy line; the frame has a smooth dark-grey stroke (front-right card). MISSING: the sailboat drawings on the right wall are blank. |
| 7 (B005, 19.0 s) | desc OFF, OFF | Desc OFF: the frame at 19.0 shows only the line and the junction ring, with no fork branches. Desc says the branches form at 18.83/18.96, so the desc is ahead of the screen (branches first visible in p08 at 22.8). The comic correctly matches the frame. OFF: the CRT shell is beige. |
| 8 (B006, 22.8 s) | desc OFF, OFF | Desc OFF: says the next-step dot appears at 22.35, but the frame at 22.8 has no dot on the CRT fork diagram (the dot first shows in p09). The comic matches the frame. OFF: the CRT shell is beige/cream, clearly not brown (zoom). |
| 9 (B007, 26.26 s) | MISSING, OFF | MISSING: the numeral reflection/ghost sweep under "1, 2," (frame: smeared mirrored "1," between 1 and 2). The comic shows clean numerals. OFF: every jar on the back shelves, side shelves and sills is recoloured uniform pale blue; the frame mixes blue-grey, tan and grey. MISSING: the sailboat drawings on the right wall are blank. |
| 10 (B007, 29.5 s) | OFF | OFF: the CRT shell is beige (right). Everything else matches: LANGUAGE MODELS spelled right, lit bulb, CRT fork with dot, card. |
| 11 (B007, 32.8 s) | OFF, NEW | OFF: the windows are filled with bright orange glare hatching; the frame shows a green tree view through clear panes (top left). NEW: stone blockwork on the left wall. OFF: the CRT shell is beige. Google text and LANGUAGE MODELS are correct. |
| 12 (B008, 35.0 s) | NEW, MISSING, OFF, desc MISSING | NEW: strong diagonal god-ray light beams from the windows across the left wall (absent in frame). MISSING: the sailboat drawings on the right wall are blank. OFF: the CRT shell is cream. Desc MISSING: the bulb/lamp object is already gone at 35.0 in the frame (and the comic), but `moves` only says the "lamp glow fades 35.12–35.95". |
| 13 (B008, 38.3 s) | NEW, desc OFF | NEW: stone blockwork on the left wall by the window. Desc OFF: the tray drop is given as 37.53–37.90, but INDEX.csv says tray landing is 37.53–38.08. Pick one. Tray, closed book, dark screen and empty table all match. |
| 14 (B009, 39.9 s) | MISSING | MISSING: the two gold title lines on the closed book's cover (left). The frame shows a border plus two horizontal lines; the comic has only the border. Camera crop, tray, keyboard and CRT edge match. |

## Totals
- CONFIRMED: 1 (p04)
- With issues: 13 (p01–p03, p05–p14)
  - Comic-image issues: 13 panels (all except p04)
  - Desc text issues: 5 panels (p01, p07, p08, p12, p13)
- Balloon text: 14/14 sensible, all ≤20 words. 0/14 comics have balloons placed yet.

## Fixes needed
Comic images (re-style from the frame, then re-check):
1. Draw the right-wall sailboat drawings in p02, p03, p06, p09, p12. They are blank frames now.
2. Make the CRT shell brown on top/back with a cream bezel, as in the frame (p01–p03, p05, p07, p08, p10–p12).
3. Remove the invented stone blockwork from the left wall in p02, p05, p11, p13. The wall is plaster.
4. p01: make the WORDS label on the book green-tinted, not white.
5. p05: show light LLM letters on a green screen and add the diagonal flash glare streak.
6. p06: make the pencil mark a smooth dark-grey stroke, not a green scribble.
7. p09: add the reflection/ghost sweep under "1, 2,". Restore the mixed jar colours (blue-grey, tan, grey), not all pale blue.
8. p11: remove the orange glare hatching from the windows and show the green tree view.
9. p12: remove the god-ray beams.
10. p14: add the two gold title lines on the book cover.
11. All panels: place the balloons from desc `text` in code, outside the keepout boxes, max 2 per panel.

Desc text (desc_v2.json):
12. p01 moves: add that WORDS is already visible rising off the open book at 1.9.
13. p07 moves: at frame_t 19.0 the screen shows no fork yet. Move the fork wording (or frame_t) to match the screen clock; the branches are first visible by 22.8. This is the same ~2 s lag between JSON keys and screen seen elsewhere in Unit 1.
14. p08 moves: the next-step dot is not on screen at 22.8. Re-time it from the screen (first seen by 26.26) or move frame_t.
15. p12 moves: state that the bulb/lamp is already gone by 35.0, not only its glow fading.
16. p13: make the tray-drop end agree with INDEX (37.90 vs 38.08).
