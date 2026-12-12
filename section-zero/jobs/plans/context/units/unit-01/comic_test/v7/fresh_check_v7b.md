# Unit 1 comic panels asp_v7g: fresh strict check v7b

Checker: a fresh read-only worker that did not use the verdicts in `fresh_check_v7.md` (that report covers `asp_v7`, not `asp_v7g`). Date: 2026-12-12, about 15:55 EST.
Inputs: the frames `groundtruth/v1/p01–p14.jpg` (1280×720) and the panels `comic_test/asp_v7g/p01–p14.jpg` (2048×1152). Both were resized to 1280×720 for side-by-sides and measurements; zooms that needed detail used 2048×1152.
Evidence is in `comic_test/v7/check_b/`:
- `sbs_pNN.jpg`: frame on top, panel below
- `sheet_pNN.jpg`: zoomed crops of the CRT, book, brush jar, back shelf, right wall, left wall, stool vase, table and words
- `details_A.jpg` / `details_B.jpg`: book, brush jar, stool vase, right wall and left wall for all 14 panels
- `brushjar_all_p01_p13.jpg`, `pillars_all.jpg`, `lwall_full_p09_p13.jpg`, `lwall_texture_p03_p10_p12.jpg`, `lwall_beams_p06_p08_p09_p12.jpg`
- `crt_screens.jpg` (p01, p05, p08–p11, p13), `misc_zoom.jpg` (tray, book, bulb, keyboard), `p01_words_zoom.jpg`, `p14_top_band.jpg`
- `region_means.json`: PIL region means
Rules: comic ink outlines and cel shading were ignored. CONTENT = something that misleads about what the video shows. LOOK = colour, brightness or texture drift, or a seam, blur or patch artefact, that a viewer would notice side by side. Tiny differences were not counted.

## Measurements (summary)
- p01–p13 are globally colour-matched to the frames. Whole-frame mean RGB is within ±3 per channel. Region means (V) for the CRT, book, brush jar, back shelf, right wall, left wall, stool vase and table are all within ±7, most within ±2.
- Blurred mean absolute difference vs the frame is 2.2–3.5 for p01–p13, but **18.5 for p14**.
- p14 is **+16 brighter** overall: mean RGB 143/97/62 → 159/114/77. The tray interior is 186/174/151 → 202/188/162. The left table area is 151/84/39 → 164/102/55.
- Brush-jar body colour matches, about 126/90/54 vs 118–124/84–90/50–56. The difference is the speckle pattern, not the colour.

## These checks passed on all 14 panels
- On-screen words are correct: LLM, WORDS (except the book-face WORDS in p01, see below), NUMBERS, ENGLISH, "1, 2, 3…", LANGUAGE MODELS (p10–p12), Google (p11–p12).
- The CRT fork diagram has the same shape and junction ring as the frames (p08–p10). The card, pencil, curve, junction ring and dashed fork match (p06–p12).
- The lamp is a bare clear bulb on a brass base: lit in p10, unlit in p11, gone in p12.
- Four framed sailboat drawings are on the right wall.
- There is no ivy on the pillar between the windows. The ivy is only at the top-left and down the far-left edge, as in the frames.
- There are no stone or brick walls.
- Back-shelf and right-wall jars are muted navy, teal, grey-green and tan, matching the frames. There are no powder-blue jars.
- p13 has a dark screen, the closed red book and the tray, matching the frame.

## Verdict table

| Panel | Beat / time | Content | Look | Verdict |
|---|---|---|---|---|
| p01 | B001 1.9 s | 1 | 2 | **OFF** |
| p02 | B001 4.0 s | 0 | 2 | LOOK |
| p03 | B002 8.0 s | 0 | 0 | CONFIRMED |
| p04 | B003 10.6 s | 0 | 1 | LOOK |
| p05 | B003 12.3 s | 0 | 0 | CONFIRMED |
| p06 | B004 15.9 s | 0 | 2 | LOOK |
| p07 | B005 19.0 s | 0 | 0 | CONFIRMED |
| p08 | B006 22.8 s | 0 | 0 | CONFIRMED |
| p09 | B007 26.26 s | 0 | 0 | CONFIRMED |
| p10 | B007 29.5 s | 0 | 1 | LOOK |
| p11 | B007 32.8 s | 0 | 0 | CONFIRMED |
| p12 | B008 35.0 s | 0 | 1 | LOOK |
| p13 | B008 38.3 s | 0 | 0 | CONFIRMED |
| p14 | B009 39.9 s | 0 | 3 | LOOK |

**Totals: 7 CONFIRMED, 6 LOOK, 1 OFF** (1 content issue and 12 look issues).

## Per-panel notes

### P01: OFF
- CONTENT: the WORDS label rising off the book face is garbled. The letters are scrambled or mirrored and do not read as "WORDS" (`p01_words_zoom.jpg`). The frame shows a clean pale-mint "WORDS". This is a wrong word at the beat's key moment.
- LOOK: the brush jar has dense dark polka dots. The frame has faint blue-grey speckles on tan.
- LOOK: the faint page lines on the book are gone, and the page edge has a dashed, jaggy outline artefact.

### P02: LOOK
- LOOK: the jars on the right-wall shelves have blue polka dots. In the frame they are plain muted grey-green and tan (`sheet_p02.jpg`, right-wall crop).
- LOOK: the brush jar and the stool vase have distinct blue dots. The frame has faint speckles. This item is minor.
- WORDS, NUMBERS, LLM, the book and the left wall match.

### P03: CONFIRMED
- WORDS, ENGLISH, LLM, the book (faint lines kept), the walls and the jars all match. The brush jar has only moderate dots, which is not counted.

### P04: LOOK
- LOOK: the brush jar has the densest dark polka dots in the set (`brushjar_all_p01_p13.jpg`, 4th pair). The frame has faint speckles.
- "1, 2, 3…", the curl arrow, WORDS and LLM match.

### P05: CONFIRMED
- The CRT flash (lighter green with a diagonal glare streak) matches. The room grade matches: table V 132 vs 132. The brush jar has moderate dots, which is not counted.

### P06: LOOK
- LOOK: orange diagonal sun-ray beams cross the pillar and the second window on the left wall. The frame has none (`lwall_beams_p06_p08_p09_p12.jpg`, top row).
- LOOK: the brush jar has strong dark polka dots.
- The card, pencil and curve match.

### P07: CONFIRMED
- The route curve, junction ring, card and pencil match. The brush jar is plain glaze. The walls match.

### P08: CONFIRMED
- The CRT fork diagram matches in shape and has a ring. The panel's lines are thinner and outlined rather than solid glow, which is not counted. The card fork matches.
- There is a faint light streak near the top of the second window. It is too slight to count.

### P09: CONFIRMED
- The "1, 2, 3…" pulse and its glow/reflection match. The screen fork with its pulse dot matches. The brush jar has moderate dots, which is not counted.

### P10: LOOK
- LOOK: the left wall, beside and below the big window, is covered in heavy vertical ink scratches. It reads as a planked or boarded wall, where the frame shows smooth mottled plaster (`lwall_texture_p03_p10_p12.jpg`, middle pair).
- The LANGUAGE MODELS sign, the lit bare clear bulb on its brass base, and the screen fork all match.

### P11: CONFIRMED
- Google on the CRT matches. The panel letters are slightly outlined but read cleanly. The unlit bulb and the sign match.
- There is light vertical hatching on the left wall, much weaker than in p10, which is not counted.

### P12: LOOK
- LOOK (patch artefact): a pale, blotchy cream patch with hard edges sits on the left wall below the big window. It is not in the frame. Local stddev is 18/14/10 vs the frame's 8/7/8 (`lwall_full_p09_p13.jpg`, p12 row).
- The book turning, the fading WORDS and "1, 2, 3…", Google, the sign and no lamp all match.

### P13: CONFIRMED
- The tray matches (interior 185/173/149 vs 186/174/150), as do the closed red book and the dark screen. A very faint diagonal light on the second window is not counted (the pillar mean is the same).

### P14: LOOK
- LOOK: the panel is clearly brighter and yellower than the frame: whole mean +16, tray +16, table +13 to +18.
- LOOK (artefact): in the top band, the back table's solid dark apron is replaced by open floor planks with a dark diagonal smear across them (`p14_top_band.jpg`).
- LOOK: the tray interior has scattered white flecks. The frame's tray is plain, evenly mottled beige.
- Not counted: the keyboard has bold, legible key letters where the frame has faint letters.
- The geometry matches: the tray, book and CRT positions are aligned.

## Redo list
1. **p01 (OFF)**: re-letter the book-face label so it reads "WORDS" cleanly in pale mint, as in the frame. Restore the faint page lines and fix the dashed page edge. Tone the brush-jar dots down to faint speckles.
2. **p02**: remove the blue polka dots from the right-wall jars (plain muted glaze). Tone down the brush-jar and stool-vase dots.
3. **p04**: tone the brush-jar dots down to faint blue-grey speckles.
4. **p06**: remove the sun-ray beams on the left wall/second window. Tone down the brush-jar dots.
5. **p10**: replace the vertical plank-like scratches on the left wall with smooth mottled plaster.
6. **p12**: remove the pale blotch patch on the left wall below the window.
7. **p14**: bring the brightness down to the frame (about −16 overall). Restore the back table's solid apron and remove the smear. Remove the white flecks from the tray.

Not counted, but would tighten fidelity if touched: the CRT glyph and diagram lines are outlined rather than solid glow (p01, p05, p08–p11). Brush-jar dots of moderate density appear in p03, p05, p09, p12 and p13.
