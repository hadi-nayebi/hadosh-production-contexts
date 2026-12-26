# Unit 5 · Ravi v5 — review (Dec 23, 2026, 23:34–00:05 EST)

Review worker, changed nothing. No Blender. ffmpeg one process at a time, `-threads 2`.

## Verdict: PASS WITH 2 FLAGS + 1 FAIL — needs one small fix pass before Hadi watches

- **FAIL — B event (f1648–1726) runs off the frame.** The B grid lines hit the top and bottom edges hard, and the ring touches the bottom edge. Same defect that C was shrunk to 85 % to fix. Fix it the same way: shrink B (or its fade radius) so every line dissolves inside the frame. Re-render only f1648–1726 and splice it in.
- **FLAG — photo 02 underlines touch the cards.** No gap at all under the new taller B040 cards (v3 had about 4 px). Lower them about 4 px.
- **FLAG — Unit 5 → Unit 6 join.** The v4 head fix shrank the houseboat and cutter heads in Unit 5. The current Unit 6 (`Unit-06-Ravi-v2.mp4`) starts with the old bigger head, so it visibly grows at the cut. This goes away once Unit 6 gets its own flicker-fix render. Check the join again then.
- Everything else passes: grid look and pulse, arrows on top, no pulse in pauses, f1962 fixed, C edge ≤2/255, audio bit-identical, loudness as logged.

Reference note: **there is no `Unit-05-Ravi-v4.mp4`**. CHANGES.md says the v4 scene was never rendered on purpose. So the comparison is **v3** (`deliver/Unit-05-Ravi-v3.mp4`), and the diffs include the v4 head fixes as well as the v5 grid.

## Method
- One full decode pass of v3 and v5 side by side, 3,095 frames (`/tmp/r5/pass.py`). Per frame: mean and max |Δ| per pixel, count of pixels with Δ>12, diff bounding box, saturated-pixel count, frame-to-frame change, and the left-edge (x 0–7) Δ.
- 58 frames pulled from both files as PNGs for crops. Crops are in `review-v5/crops/`.

## Checks

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Grid look/pulse per event | **A1 PASS, A2 PASS, C PASS, B FAIL (edges)** | Sheets `crops/s1.png` (f345, 400, 457, 683, 744), `s2.png` (f1100, 1343, 1688, 1706, 1962), `s3.png` (f2119, 2600, 2782, 2888, 2946); each row is v3, v5, diff×8 at 0.5× zoom. A1 is faint (Hadi's choice) and fades sideways with no hard line end. A2 opens from f694, holds steady f792–840 (Δ>12 count flat at 35.8k ±0.1k), then fades f846–880. C at f2946: the grid sits well inside the frame. **C left edge x=0–7: grid-added light max 2/255 on every frame f2880–3000 (limit 3) → PASS.** No oval outline anywhere. The ellipse you see at f744 / ring at f1688 and f1706 is the pulse ring, which is the intended vocabulary. **B: grid-added light on the frame edges (luma Δ v5−v3): f1680 top 25 / bottom 43; f1688 71 / 79; f1700 85 / 145; f1706 top 90 / bottom 184 (bottom rows: 635 px >3; last row y=719: 43 px >10, max 149, the ring crossing the edge); left edge 6–8.** A1, A2 and C edges are all ≤3–4 (f784 right edge 4). At 400 px you can see B's lines run to the top and bottom of the frame (strip, f1680 and f1706). |
| 1b | Mask-step notches at f345 / f744 / f1706 near the hub | **PASS (visual), not provable numerically** | 4× crops `crops/n345.png`, `n744.png`, `n1706.png` (rows: v3, v5, grid-added light ×10), plus `crops/hub-8x-stretch.png` (8×, contrast ×2.2). The lines thin out and pass under the arrows smoothly. I found no notch or step in any line near the hub or the heads. Line profiles from the diff are polluted by arrows crossing and by the v4 head changes; CRF noise is ±2/255, so a 2/255 step can't be measured from the encode. This agrees with the build's estimate of 1.8–2.2/255. |
| 2 | Arrows and labels on top of the grid | **PASS** | n345/n744/n1706 and f744/f784: the grid stops under every shaft, head, axis tag (SPEED / SIZE / HISTORY) and boat card. No grid line crosses over an arrow. |
| 3 | No pulse in question pauses | **PASS** | f821–826 is inside A2's flat hold: count steady (f816 35,811 → f822 35,822 → f828 35,825), no ring (`crops/pauses-sheet.png`: f784, 815, 821, 827, 1439, 2832). f1439 and f2832 have no grid; diff is noise. |
| 4 | Head-size jumps, esp. f1961–1963 | **PASS (f1960–1964); rest by proxy** | `crops/f1960-1964-v5.png`: the star is identical across all 5 frames. The v3 one-frame collapse at f1962 is gone (v3 vs v5 at f1962: 55,745 px changed, the v3 collapse). Saturated-pixel count f1960–1964: 2525, 2460, 2615, 2596, 2597 (largest step 6.3 %, below 8 %). Elsewhere I had no scene data (no Blender), so I relied on the build's kit QA (0 jumps). The v3→v5 diffs at f1100, f2992 etc. are the intended smaller houseboat and cutter heads. |
| 5 | Photo 02: B040 + underlines | **B040 PASS; underlines FLAG** | `crops/f0630-v5-full.png`, `crops/photo02-underlines-3x.png` (3×; f615 / 630 / 651; columns: v3 runabout, v3 yacht, v5 runabout, v5 yacht). New print is in, with bigger lowercase cards. Underline widths match the new cards end to end (runabout 282–417, yacht 901–999). **Underlines touch the card: runabout card fill ends y=459, border y=460–461, underline y=462–465, so the gap is 0 px. v3 had about 4 px.** The underline doesn't cover any lettering, but it reads as stuck to the card. Fix: move all five down about 4 px (5 px with a 1 px border clearance). I only measured runabout and yacht directly. Galleon, cutter and speedboat use the same method, so the same fix applies. |
| 6 | Nothing else changed | **PASS** | Outside the grid, photo and head-fix ranges, the diff is render/encode noise: f2006–2505 max Δ 51, average 2.3k px >12, all on anti-aliased edges (s3 diff column: faint outlines only, no shape or position change). f2547–2836 max Δ 29–65 on a few hundred px. The 395 fully quiet frames have mean Δ ≤1.0. Tags, cards, text, SIZE/HISTORY and boats are in the same positions. |
| 7 | Phone 400 px legibility | **PASS** (B edge visible, see #1) | `Unit-05-v5-phone-strip.png`. A1 is a faint wash, A2/C read as a floor grid, and the ring reads at 400 px. Photo 02 card names are readable. |
| 8 | Joins | **U4→U5 PASS; U5→U6 FLAG** | `crops/joins.png`. Unit-04-Ravi-v4 last frame → U5 f1: mean Δ 1.49, p99 6 (same dark field and orange dot; the soft glow differs slightly, within encode). U5 f3095 → Unit-06-Ravi-v2 f1: mean 0.33, but **max 206 on the lower light-blue (cutter/houseboat) head, which is bigger in U6**. v3→U6 was mean 0.28 with no head pop. U6 needs its own head fix rendered, or check this join again after it is. |
| 9 | Frame count, audio, loudness | **PASS** | 3,095 frames, 1280×720, 30/1, 103.166667 s. AAC stream sha256 `344fb025…` is identical in v3 and v5, and so is the decoded PCM (sha256 `d39e3e0f…`), so the audio is bit-identical to the earlier delivery. ebur128: true peak −1.8 dBFS, LRA 3.2 LU; matches the log (−14.8 LUFS / −1.8 dBTP). |

## Recommended fix (one small pass)
1. B: shrink the grid scale (as C was, about 85 % or whatever keeps every line and the ring at least 8 px inside at f1680–1712). Re-bake only B.
2. Photo 02: lower the five underlines about 4–5 px.
3. Range-render f538–706 + f1648–1726 and splice into v5, with the audio copied. Then re-check edges (limit ≤3/255) and the underline gap.
4. Re-check the U5→U6 join after Unit 6's head fix is rendered.

## Files
- `review-v5/Unit-05-v5-phone-strip.png`: 9 frames at 400 px (f345, 400, 620, 717, 744, 1680, 1706, 2927, 2960)
- `review-v5/crops/`: s1/s2/s3 sheets, n345/n744/n1706 (4×), hub-8x-stretch, photo02-underlines-3x (3×), f0630-v5-full, pauses-sheet, f1960-1964-v5, joins
