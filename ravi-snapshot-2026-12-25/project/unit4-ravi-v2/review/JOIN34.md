# Unit 3 → 4 join: review (measure only, nothing changed)

Reviewer: Ravi review worker · Dec 23, 2026 ~18:10–18:25 EST · no Blender used.

Inputs: Unit 3 v3 last frame 4084 (`unit3-ravi-v3/deliver/Unit-03-Ravi-v3.mp4`; 4,084 frames counted), Unit 4 v2 scene proofs `checks/speed-f1.png` (frame 1), `checks/axis-f300.png`, `checks/speed-f1139.png` (current scene, after colour fixes). Old pair for reference: Unit 3 v2 last frame, Unit 4 v1 frame 1.
The Unit 4 render running now (`render-v2/seg/s1`, frames 1–400) had only 80 frames as PNGs and no mp4 at review time, so proofs were used.

Evidence: [join34-sheet.png](join34-sheet.png) (4 panels), [asc-crops.png](asc-crops.png), `asc.py`, `asc.json`, `asc-halfmax.json`, `cards-join.json`, `fr/`.

## 1. Boat-name size (ascender of descender-free words: houseboat, coracle, carrack, hovercraft, runabout; baseline → top of l/h/b/k)

| Frame | Measured ascender | Approved |
|---|---|---|
| Unit 3 v3 last (4084) | **21 px** at half-max edge, 22 px full ink, all five words | 20 |
| Unit 4 v2 frame 1 | **mixed: 18–21 px** (houseboat, hovercraft, runabout 21; coracle 19; carrack 18) | 20 |
| Unit 4 v2 frame 300 | **17 px** (houseboat) | 20 |
| Unit 4 v2 frame 1139 | **17–18 px**, all five words | 20 |
| Unit 4 v2 frame 1514 | no proof exists. Frame 1514 uses the same static camera as 300 and 1139 (frames 97–1788) with the same card scale, so expect 17–18 px. Confirm on the next render. | 20 |

## 2. Answer: Unit 4's boat names are about 18 px wherever narration reads them, not 20

The names are not 20 px at the read frames. They measure **17–18 px through the whole static-camera section (97–1788)**. At frame 1, on the overhead tray camera, they are a mix of 18–21 px, because the card scale was fitted for the 3D camera at frame 1095, so tray-camera perspective changes the size per card.

Cause, from `scripts/u4_labels.py` and `CHANGES.md`: the sizing used `RENDER_GLYPH = 0.82`. That factor was verified as "boat ascender ≈20 px" from a *longship/kayak ink height of 24 px including descender*. With Lora's descender included, 24 px of ink is an ascender of about 17.5 px. So the calibration undersizes by about 12%. The fix is to scale the boat-name ink (and its card, which is sized from it) by about **×1.14**, then measure on pixels until it reads 20 px.

Axis caps were not part of this check. The SPEED cap was proven at 16 px by the colour worker.

## 3. Card positions, Unit 3 last vs Unit 4 frame 1: same shot, different cards

**Same shot.** The camera, tray and props are identical. Mean absolute pixel difference is 1.8–2.9 out of 255 on the book, keyboard, tray edge and lower-left grid, which is encode-level noise. The axis pills EARLIER, RECENT and SIZE match too (3.1–3.3). The old pair (Unit 3 v2 last frame vs Unit 4 v1 frame 1) is a pixel-for-pixel continuation, including every card. Unit 4 frame 1 **is meant to continue Unit 3's last frame exactly**: a cut on an unchanged shot.

**Cards no longer match.** Unit 3 v3 enlarged and moved its cards. Unit 4 v2 kept the v1/v2 positions and resized them its own way. Word centres, Unit 4 minus Unit 3 (px):

| boat | dx | dy | word width U3 → U4 |
|---|---|---|---|
| longship | **+40** | 0 | 115 → 97 |
| trireme | −30 | +12 | 104 → 87 |
| carrack | **−52** | +8 | 102 → 86 |
| speedboat | **−61** | −9 | 137 → 135 |
| hovercraft | +11 | **−52** | 143 → 143 |
| runabout | **+40** | 0 | 125 → 123 |
| kayak | 0 | −5 | 78 → 68 |
| canoe, coracle, galleon, yacht, houseboat | 0 | 0 | 77→68, 97→87, 96→84, 74→70, 139→137 |

The task brief put the longship card about 70 px right. Measured on the word centre, it is **+40 px**. The card edges differ by more, because Unit 3's card is wider.

Other differences on the cut:
- **Readout `[6, 2]`**: diff 80/255. Unit 3 grew it to 24 px and placed it left of hovercraft. Unit 4's is smaller and sits lower.
- **SMALLER**: diff 28/255. It is slightly shifted or sized differently.
- **Arrow heads mid-tray**: diff 9/255, small. This is probably the canoe/kayak overlap shrink (×0.904 in Unit 3; Unit 4 uses its own keyed shrink). Check it on the fixed frames.
- **Focus cards**: in Unit 4, houseboat and speedboat are about 1.3× context size. In Unit 3 v3 they are the same size as the others, with a uniform 3 px honey border.

## 4. Verdict

**FAIL: the join is not seamless. The Unit 4 render now running is NOT valid and must be redone.**
- It renders boat names at 17–18 px in every frame where they are read, against the approved 20 px. That alone invalidates the whole render, because names are on screen through most of the unit.
- Its frames 1–~97 cannot match Unit 3's last frame either.
- Every frame it renders now is wasted. The render-slot holder should stop it, and it should restart after the fix below. It was at frame ~80 of segment 1 (1–400) at 18:09 EST.

What Unit 4 must change, *after* Unit 3's 20 px fix is final (Unit 3's last frame is the reference, so take it from the fixed Unit 3 scene, not from today's v3):
1. **Boat-name size at read frames**: scale the boat ink by about ×1.14 and resize the card from it, until the ascender measures **20 px on pixels** at frames 300, 1139 and 1514 (half-max edge, l/h/b ascender, same method as the table above). Remove the 0.82 factor or recalibrate it on pixels. Keep all key times.
2. **Frame 1 = Unit 3 final frame exactly**: for frames 1 up to the start of the camera move, every card (13 boats) must match Unit 3's fixed last frame in world position, scale, card extent, border width and colour. The same goes for the `[6, 2]` readout (size and place), SMALLER, the axis pills and the arrowhead shrink. The clean source is to copy each object's world transform and card extents from the fixed Unit 3 scene at frame 4084. Then let the cards travel and resize to their 3D-map layout during the existing transition, frames ~33–97, on the existing transition keys. Tween only. No new beats and no pops.
3. **Focus-card size**: Unit 3 ends with houseboat and speedboat at context size with honey borders, and Unit 4's opening has them at about 1.3×. Either Unit 4 starts at Unit 3's size and grows them during the transition, or both units use the same size at the cut. Frame 1 must equal Unit 3's last frame.
4. **Proof before the full render**: render Unit 4 frame 1 (`-t 1`, under the lock) and diff it against Unit 3's fixed last frame. Pass when card and readout regions differ by encode noise only (mean abs ≤ 4/255, like the background now), and all boat names measure 20 px at 300, 1139 and 1514.

No Blender was run. No file outside `unit4-ravi-v2/review/` was written.
