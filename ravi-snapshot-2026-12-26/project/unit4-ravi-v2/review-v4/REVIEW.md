# Unit 4 v4 — review (Dec 23, 2026, 22:48–23:00 EST, ~12 min wall incl. 6.5 min decode)

Reviewed `deliver/Unit-04-Ravi-v4.mp4` (1,962 frames) against `deliver/Unit-04-Ravi-v3.mp4`, the approved
prep render `origin-grid/prep-u4/proof/after/`, and Unit 3 v5's last frame. No Blender; one ffmpeg decode at a
time, `-threads 2`. Full per-frame diffs in `framediff.json` (640×360 grey proxy, `scan.py`); full-res frames in
`fr3/`, `fr4/`; evidence in `ev/`.

**Verdict: PASS, 1 flag (lines still lit where they leave the frame edge — bigger than the known 14–17/255).**

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Grid fade f176 / f491 | **PASS, 1 FLAG** | see below |
| 2 | Grid over time 77–1802, seams | **PASS** | `ev/grid-over-time-v4.png` |
| 3 | B040 inset | **PASS** (inherits the edge flag) | `ev/inset-v3-v4-2x.png` (2×) |
| 4 | Nothing else changed | **PASS** | `ev/diff-v3-v4-sheet.png`, `ev/diffmax-77-1802-x4.png` |
| 5 | Phone legibility 400 px | **PASS** | `Unit-04-v4-phone-strip.png` |
| 6 | Join Unit 3 v5 → Unit 4 | **PASS** | 1.96/255, unchanged |

## 1. Grid fade (f176, f491)
- v4 **is the approved render**: v4 vs prep `proof/after` mean 1.77 (f176) / 1.73 (f491) /255 — same as v3 vs
  prep `proof/before` (1.73 / 1.76), i.e. encode noise. So the prep grid-only numbers (worst end 96–101 → 2.72 /
  2.76/255, 0 ends over 3/255, no oval contour) carry over to the delivered file.
- Direct profile on the mp4 (grid light = frame − `iso/nogrid` plate, peak over ±2 rows):
  - f176 row 391 (the line that hard-ended right of the speedboat card): **v3** 223 → 9 between x 1130 and 1140
    (one-step end). **v4** 119 at x 1060 easing to 42, 33, 28, 21, 14, 9, 6 by x 1136 — a dissolve, no end step.
    Max step/px (7-px smoothed, x>1000): v3 32.7 → v4 17.7 (the 17.7 is a crossing depth line, not an end).
  - f491 row 361: v3 223 → 1 at x 1130–1140; v4 139 → 47 → 16 → 7 by x 1136. Max step/px v3 31.9 → v4 8.2.
  - Left ends fade the same way (f176 row 391: v3 jumps 3 → 142 at x 140–150; v4 2 → 12 → 31 → 51 over 30 px).
- Crops: `ev/crop3x-f176-right.png`, `ev/crop3x-f491-right.png`, `ev/crop3x-f176-left.png`,
  `ev/crop3x-f491-center.png` (all **3× zoom**, v3 / v4 / |diff|×4); grid light alone
  `ev/gridlight-f176-f491-v3-v4.png` (1×, brightness ×3). No visible line end and no oval boundary inside the frame.
- **FLAG — lines still lit at the picture edge.** Because widths are now held through the fade (A), several
  foreground lines run off the frame before they reach zero. Grid light in the outer 8 px columns:
  - right edge f176: 44.5 (row 425, principal X axis), 35.6 (413), 32.6 (438); v3 had only the axis lit (106) and
    others ≤5.4.
  - right edge f491: 52.7 (377, principal axis), 44.0 (368), 34.8 (378), 33.2 (399); v3 axis 115, others ≤11.8.
  - left edge f176: 19.8 (axis), 11.0, 7.8; f491 left ≤5.1.
  So the right edge reads ~33–53/255 over a near-black background — more than the 14–17/255 noted from B040.
  It is a frame cut (lines leave the picture), not an end or an oval; at 400 px it shows as faint lines running
  off the right side at f176/f491. Hadi's call: accept, or pull the oval's horizontal extent in so the right-hand
  lines are dark by x≈1270 (scene-only change, re-render 77–1802).

## 2. Grid over time
- 40 sampled frames (77, 78, 80, 85, 90, 100, every 60 from 137 to 1757, 1795–1803): grid builds from f77 (faint)
  to full by ~f137, steady, no frame where it pops in/out.
- Flicker: consecutive-frame mean diff of v4 matches v3 within ±0.37/255 everywhere 78–1803 (largest 121, 197,
  241, 401 — v3's GOP steps, not v4). Only spikes in v4 are the shutter flash f699–705 (56.7, 63.7…), as in v3.
- Collapse 1801–1802: consecutive diff 0.01 / 0.01 (v3 0.00 / 0.01) — invisible step, smooth.
- Seams (v4 vs v3, proxy mean): f76 0.64 / f77 0.71 and f1802 0.17 / f1803 0.14 — matches build's 0.69/0.75 and
  0.17/0.14 within proxy rounding. Consecutive diff across the splice equals v3's (f77 6.82 vs 6.85; f1803 0.16 vs
  0.08 — both sub-visible).

## 3. B040 inset (`ev/inset-v3-v4-2x.png`, 2× zoom, crop 0,0–330,200)
- Shutter flash f699–703 full white in both; f697 and f705 clean.
- New photo shown from f735 (still at f760): bigger boat cards matching the live scene (deliberate), lowercase
  Lora names, LANGUAGE MODELS sign visible behind, "02" tag kept. Grid in the photo is faded (no hard ends); faint
  lines toward the right edge of the photo, same flag as §1.

## 4. Nothing else changed
- v3↔v4 whole-frame mean: f1–76 max 0.71 (avg 0.19), f1803–1962 max 0.98 (avg 0.41), p99.9 ≤8.4 — encode noise
  outside the render range. Inside 77–1802 max 1.12 (f187), all of it on grid lines (`ev/diffmax-77-1802-x4.png`).
- Regions at item frames (mean, p99.9 /255): bottom pills/boats y480–720 0.15–0.69 (≤12); top labels
  y100–330 0.13–0.85 (≤19, the principal vertical axis line passes through); f735 top 122 = the new inset photo.
  Item 12 glows f1139, item 13 houseboat apex f1222, item 14 underline f1530/1536/1542: diff images show only
  grid lines plus encode-level edge speckle; cards, arrows, pills, readout unchanged.

## 5. Phone legibility (`Unit-04-v4-phone-strip.png`, frames 5, 176, 491, 735, 1139, 1272, 1514, 1700, 1962 at 400 px)
Grid reads as a light floor plane and stays behind arrows and labels; outer lines calmer than v3 (B). All labels
readable. Only note: the edge-lit lines in §1 are visible as faint strokes off the right side at f176/f491.

## 6. Join
Unit 3 v5 last frame (f4084 of 4,084) vs Unit 4 v4 f1: **1.96/255**, identical to v3 (v3 f1 vs v4 f1: 0.00).
