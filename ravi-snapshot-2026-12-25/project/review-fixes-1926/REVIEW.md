# Review: Unit 3 v5 and Unit 5 v3 (Dec 23, 2026, 19:26–19:37 EST)

Review worker. Nothing was changed. I decoded each film once and the comparison film alongside it in the same process (psnr + selected frames + 640×360 grey stream). The other ffmpeg runs were small seeks, one at a time. No Blender.

## Verdicts

| Check | Result |
|---|---|
| Unit 3 v5: frames / format / audio | **PASS**: 4,084 frames decoded, 1280×720, 30 fps; audio stream MD5 identical to v4 |
| Unit 3 v5: only 2885–2915 changed | **PASS**: outside the range, max RMSE 1.59 and mean 0.38 (CRF 15 re-encode); inside, ≤1.23 |
| Unit 3 v5: pulse on "both" (f2890–2899) | **PASS**: rises at 2890, peaks 2893–2895, back near baseline by 2901. v4 peaked at 2901–2904 |
| Unit 3 v5: visible at 400 px | **FLAG (minor)**: visible but subtle at phone size (see `u3v5/pulse-phone-v5-vs-v4.png`) |
| Unit 3 v5: seams 2884/2885 and 2915/2916 | **PASS**: frame-to-frame step 0.38 / 0.35 mean (≤1.5 per tile), which is render grain, not a pop |
| Join 3→4 (v5 last frame vs Unit 4 v3 f1) | **PASS**: mean abs 1.96, luma step −0.01 (v4 read 1.94, so no change) |
| Unit 3 overlapping heads (canoe/kayak, houseboat/speedboat) | **PASS**: static shrink factors; head tiles silent through 2600–4084 apart from smooth colour fades (3466–3478, 3833–3846) |
| Unit 5 v3: frames / format / audio | **PASS**: 3,095 frames decoded, 1280×720, 30 fps; audio stream MD5 identical to v2 |
| Unit 5 v3: only 409–539 changed | **PASS**: outside the range, max RMSE 0.98 and mean 0.39; inside, mean 5.2 (the tags) |
| Unit 5 v3: boat names 20 px | **PASS**: baseline to the top of b/d/h: speedboat 20 at f440, f500 and f530; houseboat 20 at f500 and 21 at f530 (row quantisation). v2 read 15–16 |
| Unit 5 v3: cards fit, no clipping | **PASS**: top pad 6 px. Speedboat descender sits 2 px inside the card's inner box, clear of the rim (`u5v3/tags-440-500-530.png`) |
| Unit 5 v3: seams 408/409 and 539/540 | **PASS**: steps identical to v2 at every seam frame (e.g. 539→540: 4.04 in v3, 4.02 in v2; that is scene motion) |
| Join 4→5 (Unit 4 v3 last frame vs Unit 5 v3 f1) | **PASS/FLAG**: mean abs 1.49, luma step −1.33 on a dark frame. Unit 4's own last frame-to-frame step is 0.68. Small, but a cut you can measure. It is the planned music restart; judge it in the joined watch |
| Join 5→6 (Unit 5 v3 last frame vs Unit 6 v2 f1) | **PASS**: mean abs 0.28, luma step −0.03 |
| **Unit 5 arrowhead flicker** | **FAIL**: same flicker Hadi found in Unit 6 (below) |
| **Unit 5 single-frame glitch f1962** | **FAIL (pre-existing in v2)**: below |

## FAIL 1: Unit 5 has the Unit 6 flicker

- **What you see.** At the bottom of the star, the teal houseboat arrow and the light-blue arrow beside it sit almost on top of each other. Their heads swap: one big and one small, then the reverse, often every 1–3 frames. The time is about 0:31–0:38 (f924–f1142 confirmed), while the star is shown from the low angle.
- **Evidence.**
  - `u5v3/fl-920-998.png` and `u5v3/fl-1060-1134.png` (every 2nd frame, full-resolution crops).
  - `u5v3/sheet-1137-1144.png` (every frame: 1139 light-blue big, 1140 teal big, 1141 light-blue big, 1142 teal big).
  - `u5v3/pair-flicker-plot.png` and `u5v3/pair-area.json`: 41 jumps over 200 px in the teal area between consecutive frames, f924–f1136.
- **Cause (same code as Unit 6).** Unit 5's arrow pass (`arrows-and-gaps/work/generators/unit-05/arrow_hook.py` → `kit/arrows.py separate_baked_heads`) re-decides on every frame which overlapping head is smaller and shrinks only that one. For two near-equal heads, that choice flips as the camera moves. The Unit 6 fix (`unit6-ravi-v2/flicker/fix_factors.py`) holds one factor per overlap episode and shrinks equal heads together.
- **Start and end not fully established.** The pixel detector cannot separate the flicker from Unit 5's constant motion elsewhere. Unresolved windows:
  - f752–757
  - f1286–1320 (camera swing; this pair and the orange pair are merged there)
  - the bend f1655–1707
  - f1863–1934
  - f2035–2155
  - f2249–2268

  At f1664–1676 I checked by eye: the teal/light-blue pair holds steady there.
- **Fix needed.** Run the Unit 6 worker's `dump_heads.py` on `Direction-05-Ravi-v3.blend` (read-only, under the lock). Then apply the `fix_factors.py` rule to Unit 5 and re-render only the affected ranges. Because the code is shared, also fix `separate_baked_heads` itself, so that no later unit inherits it.

## FAIL 2: Unit 5 f1962 single-frame glitch (already in v2)

- At f1962 (about 1:05.4), the whole star shrinks to a small bundle at left for one frame. f1961 and f1963 are near-identical.
- v2 shows the same thing: the frame-to-frame diff for 1960→1964 is 0.50, 3.62, 3.65, 0.00. So the glitch is not new in v3; v3 frames outside 409–539 are v2 re-encoded.
- Evidence: `u5v3/sheet-1958-1965.png`.
- Not checked: v1, and the cause, which is likely a camera/visibility key at 1962. This needs a one-frame fix in the same pass as the flicker.

## Method note

- The tile flicker detector catches the known Unit 6 flicker. Run on Unit 6 v2 f300–560, it scores ≈40 at f399–451 on the houseboat/cutter tile, against ≤2.5 background (`u6v2/flicker.json`).
- Unit 3 is calm where its heads are, so the detector settles Unit 3. Unit 5 is in motion almost everywhere, so pixels alone cannot clear it. A scene-data dump is the proof there.

All evidence is under [review-fixes-1926/](sandbox://workspace/projects/section-zero-blender/review-fixes-1926/). Scripts: `analyze.py`, `flicker.py`.
