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

## v4 re-run (Ravi, 2026-12-12 ~14:05 EST)

### Lamp finding (deviation from the brief)
The frame at P10 does **not** show a desk lamp with a shade. It shows a small bare clear-glass Edison bulb on a brass screw base with a pale green ceramic foot, sitting on the computer (asset `lamp-bulb-lit.webp`). Prompting "brass desk lamp with a shade" would have added drift, so the prompt describes the frame's own bulb: small, filament visible, soft glow inside the glass, no rays, no halo, no shade. At P11 (32.8 s) the bulb is nearly unlit (JSON `bulb-lit` fades out 30.57–31.1 local).

### What changed in the recipe
- The frame is the **only** image input. A first v4 pass wrongly used the comic JPGs (`asp/`) as input. That was comic-on-comic, so it was rejected and moved to `v4/comic_on_comic_rejected/`.
- A fresh worker check (`../fresh_check_v4.md`) found repeated content drifts in v3:
  - the CRT drawn all beige instead of brown top/back with a cream bezel;
  - sailboat drawings blanked;
  - stone blocks invented on the plaster wall;
  - orange window glare;
  - god rays.
- A universal clause fixes these. A first try (v4g) **washed out the light**, so the final clause also pins the light. The v4h template adds: "Keep the frame's own warm, dim amber lighting and its dark brown wood tones exactly: same brightness, same shadows, walls stay as dark and warm as in the frame. The computer's shell is brown on top and back with a cream bezel; the framed sailboat drawings on the right wall remain sailboat drawings; the left wall is plaster, not stone." Panel-specific lines follow (LLM light-on-green with glare streak, smooth graphite stroke, ivory numerals with reflection, dim bulb, tree view in windows, red book with two gold title lines).
- c12 (v4h) was refused by the image tool's safety check. Not retried; v3 c12 kept.

### Re-scores
Machine metric: edge / tone correlation at 640×360 (`/tmp/metric.py`). This method differs from the table above, so compare only within this column.

| Panel | v3 | v4 (installed) | kept |
|---|---|---|---|
| c01 | 0.70 / 0.89 | 0.69 / 0.91 | v4h |
| c02 | 0.59 / 0.87 | 0.72 / 0.91 | v4h |
| c03 | 0.60 / 0.90 | 0.71 / 0.92 | v4h |
| c04 | 0.68 / 0.93 | 0.68 / 0.93 | v3 (only panel CONFIRMED by the fresh check) |
| c05 | 0.66 / 0.94 | 0.65 / 0.91 | v4h (glow on screen only, LLM fixed, glare streak) |
| c06 | 0.67 / 0.92 | 0.68 / 0.94 | v4h |
| c07 | 0.60 / 0.94 | 0.69 / 0.92 | v4h |
| c08 | 0.69 / 0.94 | 0.74 / 0.94 | v4h |
| c09 | 0.64 / 0.91 | 0.71 / 0.94 | v4h (ivory numbers + reflection) |
| c10 | 0.62 / 0.91 | 0.73 / 0.93 | v4h (small clear bulb, soft glow) |
| c11 | 0.62 / 0.88 | 0.81 / 0.95 | v4h (dim bulb, tree view) |
| c12 | 0.65 / 0.90 | 0.65 / 0.90 | v3 (v4h refused) |
| c13 | 0.64 / 0.91 | 0.77 / 0.94 | v4h |
| c14 | 0.58 / 0.91 | 0.53 / 0.93 | v4h (tray tone and crop fixed, title line; edge lower from tray speckle) |
| **mean** | **0.639 / 0.910** | **0.697 / 0.926** | |

The 4 drifts named in v3 (lamp P10/P11, flash glow P5, number colour P9, tray and crop P14) are fixed by eye. The re-check by a second fresh worker is in `../fresh_check_v4b.md`.

### Test C: no frame, layout sketch from the scene JSON (P10 moment, 28.95 s local)
- **Sketch** (`testC/sketch_p10.png`, 1280×720):
  - Built by evaluating the scene JSON at that time. Includes resolved; node offset = track x/y, else box x/y; scale about origin×box; children inside parents. The evaluator was verified against the frame: WORDS and the sign land within a few px.
  - Every prop present at that moment is drawn as a flat-colour silhouette from its own asset's alpha, at its absolute box: sign, computer, bulb, CRT fork, book47, words20, numbers pose 20, card pose 9, graphite line, fork, junction ring, pencil pose 5.
  - Room drawn flat two-tone, table from the table plate's alpha.
- **Generation**: `media_generate_image` with the sketch as image 1 and c04 + c13 as style/asset references. Prompt: draw image 1's layout as a finished panel in the style and world of images 2–3, every object at exactly the sketch's position and size, listed with exact words. → `testC/testC_p10.png`.

| Test | Checklist | edge / tone (this metric) |
|---|---|---|
| B: text only + c04/c13 | 6/10 = 60% | 0.52 / 0.87 |
| **C: JSON layout sketch + c04/c13** | **7/10 = 70%** | **0.64 / 0.92** |
| Frame → comic (c10 v4h) | 10/10 | 0.73 / 0.93 |

- **Kept**:
  - camera, room, table;
  - the open book, WORDS, "1, 2, 3…";
  - the computer with keyboard and a lit clear bulb on top, at the right place and size;
  - LANGUAGE MODELS on the back bench centre (Test B had lost this);
  - the card with the wavy route, ring and dashed branch, and the pencil touching the card;
  - no invented text.
- **Lost**:
  - #1: the CRT screen shows a crossed fork-like icon instead of the frame's fork diagram.
  - #4: the card shows one dashed branch, not two.
  - #9: a stray green fork lies on the table. My sketch put the CRT-fork silhouette at its table-space box, because the evaluator does not apply the CRT's screen transform. That is a sketch bug, not a model drift.
- **Verdict**: the layout sketch pins position and size the way a frame does (+10 points over text only). Small internal drawings (screen icon, route branches) still drift.
- **Next recipe step**:
  1. Fix the evaluator for screen-space children.
  2. Paste the real screen and card drawings (asset crops) into the sketch instead of silhouettes, so their shapes are given, not inferred.

### v4 round 2 (v4i, after the second fresh check `../fresh_check_v4b.md`: 8/14 CONFIRMED, 10 content issues)
Panels p05, p06, p08, p10 and p13 were redone from their frames with the issue-specific clauses:
- p05: a smooth diagonal glare band, not a crack;
- p06: ivory numerals, no window rays;
- p08: mixed jar colours, and the cream bezel, base and keyboard;
- p10: golden tree view;
- p13: warm grey-cream tray interior, not mint.

All five were installed after an eye check. The metric moved by ±0.06, within noise. The v4h versions are kept in `v4h_installed/`.

p12 was refused again by the image tool, so the v3 version stays. Its open content issues are the beige CRT top, missing sailboat drawings and god rays.

The mean over all 14 panels is in the v4 change log. A third fresh check was not run; the content state of the v4i panels rests on my eye check only.
