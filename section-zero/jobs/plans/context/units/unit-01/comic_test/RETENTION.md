# Unit 1 comic-style retention test (Ravi, 2026-12-12 ~13:40 EST)

Asked by Hadi (13:24): can our real player frames become comic panels without losing details, and can we draw panels where no frames exist?

Inputs: `../groundtruth/v1/p01–p14.jpg` (our player, 1280×720). Outputs are 2048×1152 PNG, 16:9.
Side-by-side sheet: `contact.jpg` (frame | comic, all 14 plus the Test B panel and the first c10 version). Each row is labelled with its edge and tone correlation.
Noema's style prompt: none found. Her `build_pdf.py`, `frames-inventory.md` and `review.md` contain only lettering/font rules. The style source used was `unit-01.json` → `style_preference` (Hadi 03:44: part-2 comic, realistic to existing video assets, no extra labels, not newspaper).

## Checklist (10 points per panel, 1 each)
1. CRT present with the correct screen content (LLM / fork / Google / dark).
2. Book in the correct state (open / closing / closed red book).
3. 3D labels present and spelled exactly (WORDS, NUMBERS, ENGLISH, 1, 2, 3…, LANGUAGE MODELS).
4. Card, pencil, route drawing and curl arrow match the frame.
5. Tray matches (where present), otherwise no tray appears.
6. Layout: key props within ~10% of their frame position. Checked with grounding boxes on p10/c10: every prop was within 0.5% of frame width.
7. Camera angle and framing unchanged.
8. Colour and material read as the same assets (wood, cream plastic, green screen, ceramic pots).
9. No invented objects, and no effect is exaggerated.
10. No invented text or balloons.

Machine numbers: edge-corr and tone-corr are normalised correlations of edge maps and grey tones, frame vs comic.

| Panel | Test | Score | edge / tone | Drift found |
|---|---|---|---|---|
| c01 | A | 10/10 | 0.80 / 0.89 | none (the book's tiny "WORDS" page text is in the frame too) |
| c02 | batch | 10/10 | 0.72 / 0.87 | none |
| c03 | batch | 10/10 | 0.74 / 0.90 | none |
| c04 | A | 10/10 | 0.80 / 0.93 | none; curl arrow and "1, 2, 3…" exact |
| c05 | batch | 9/10 | 0.79 / 0.94 | the screen-flash glow spills into a halo around the whole monitor (#9) |
| c06 | batch | 10/10 | 0.78 / 0.92 | none |
| c07 | batch | 10/10 | 0.74 / 0.94 | none |
| c08 | batch | 10/10 | 0.80 / 0.94 | none |
| c09 | batch | 9/10 | 0.75 / 0.91 | the enlarged "1, 2, 3…" turns yellow-tinted (#8) |
| c10 (r1, bulb) | A | 9/10 | 0.77 / 0.90 | the lamp became a big cartoon light bulb with rays (#9) |
| c10 (r2) | A + lamp fix | 9/10 | 0.71 / 0.91 | the bulb is smaller but still reads as a bare bulb (#9) |
| c11 | batch + lamp fix | 9/10 | 0.72 / 0.88 | same small-bulb drift (#9) |
| c12 | batch | 10/10 | 0.78 / 0.90 | the half-closing book is redrawn more open, but it reads the same |
| c13 | A | 10/10 | 0.76 / 0.91 | none |
| c14 | A | 9/10 | 0.77 / 0.91 | slightly more of the monitor shows at the top right; the tray inside is paler (#7 within tolerance, #8) |
| **Test A (frame→comic), 5 panels** | | **48/50 = 96%** | | |
| **All 14 frame→comic (c10 r2)** | | **135/140 = 96%** | | |
| b10_noframe | **B (no frame)** | **6/10 = 60%** | 0.67 / 0.87 | see below |

### Test B: the p10 moment with no frame, drawn from text plus the styled c04 and c13
- Kept: room, camera, table, open book, WORDS, "1, 2, 3…" in the right place, cloth, pots, windows, computer in place.
- Lost:
  - LANGUAGE MODELS became a small hand sign leaning by a back stool at the left, not a sign on the back bench centre (#3 position, #6).
  - The lamp moved behind the sign, small (#6).
  - The card's route became a jagged line, not the frame's wavy-line-with-dashed-fork; the pencil is detached; the card is smaller (#4).
  - The CRT fork became a three-way Y shape (#1).
  - The big back bench is empty (#9: arrangement invented).
- Verdict: the style and the asset look carry over very well. **The exact position, size and shape of new or changing elements do not.** Text alone can't pin those down.

## Conclusion
1. **Styling a real frame keeps the details: 96%.** All labels were spelled right. Every prop stayed within 0.5% of its position on the panel measured. No invented objects or text. The drift is only in effects. Glows and lamps get exaggerated, and lettering colour can shift.
2. **Drawing with no frame loses the layout of the moment: 60%.** It keeps the world and the style, but misplaces and reshapes whatever is new in that moment (sign, lamp, card drawing, screen picture).
3. So for parts with no frames, text is not enough. Recipe to test next: give the model **a layout sketch** as the canvas, plus the styled panels as asset references. The sketch is a rough block-out made from the scene JSON (positions, sizes, which props exist), and the model only "inks" it. That pins position and shape the way the frame does. The styled panels (c01–c14) become the reusable asset sheet for the room, CRT, book, labels, card and tray.

## Recipe that kept most (frame → comic)
- Tool: Muse image edit (`media_generate_image`), with the frame as the only image input, PNG output.
- Prompt template: "Restyle this exact video frame as a comic-book panel (modern graphic-novel look: clean black ink outlines, flat cel shading with two or three tone steps, warm palette kept). Keep EVERYTHING in the same place, same camera angle, same composition: <list every prop with exact on-screen text in quotes>. Do not add, remove or move any object. Do not add any text, labels, captions, speech balloons or sound effects. Not newspaper style, no halftone dots. Same 16:9 framing."
- Add per effect: "keep the screen flash as a soft glow on the screen only". For the lamp: "kept small with only a soft glow (not a cartoon light bulb, no rays)". This cut the bulb but didn't remove it. The next attempt should say "a small brass desk lamp with a shade".
- Listing each prop and quoting its text exactly is what kept spelling at 100%.
- Balloons were never drawn by the model. All 14 panels have clean areas, ready for balloons placed by code.

## Files
- c01.png–c14.png: all 14 comic panels, ready for the collage. c10.png is r2.
- c10_r1_bulb.png: the first c10, with the bulb drift.
- b10_noframe.png: Test B.
- contact.jpg: side-by-side sheet with metrics.
- media-generation-*.json: generation records.
