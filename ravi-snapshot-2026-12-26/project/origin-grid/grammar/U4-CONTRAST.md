# Unit 4 v4: grid hold-contrast, measured (review, Dec 24 2026)

Source: delivered `unit4-ravi-v2/deliver/Unit-04-Ravi-v4.mp4` (1962 frames, 30 fps). Read-only, ffmpeg 1 thread, no Blender.
Frames are 1-based, matching the Blender timeline. Script: `u4_contrast.py`. Data: `u4-contrast.json` (frames 77–560). Plot: `U4-CONTRAST.png`.
Scene keys were read from the existing probes (`origin-grid/prep-u4/probe2.json`, `probe3.json`). I did not open the scene.

## Method
- Grid lines are aqua, so I used the aqua index `c = G − R`. Wood, cream, labels and the orange shafts sit at or below 0, while the grid at full is about +90.
- To separate thin bright lines from the smooth background, I took a local high-pass `r = c − box15(c)`. A pixel counts as grid when r > 6.
- Per frame:
  - **line contrast** = 95th percentile of r over grid pixels, for the whole frame and for the centre (x 400–880).
  - **grid light** = sum of r over grid pixels.
- Background texture alone contributes about 300 k to grid light (f80, grid not yet lit), so treat ~300 k as the floor.
- Shafts: orange index `R − B`, same high-pass, 95th percentile, to give **shaft contrast**.
- Edges: luminance of the outermost 12 px columns, minus a 41-row running median (the background), per row. This is the same quantity the v4 review measured.

## What the grid does (scene keys + picture)
| Frames | Scene keys (all 36 lines share them) | Picture: line contrast (whole / centre) |
|---|---|---|
| 77–106 | width 0→1, colour dull teal (0.02, 0.14, 0.12) | 19 → 28 |
| 106–130 | held | 28.5 flat |
| 130–190 | grid rises from the tray (z 0.04→1.30) while colour brightens to aqua (0.28 at f166, 0.29 at f191) | 26 → peak **48.7 at f176**, then **falls to 37.7 at f184** (−23%) and settles at 38–40 by f202 |
| 191–497 | **colour and width constant** (0.29, 0.65, 0.60; width 1) | **hold: mean 40.3, sd 1.3** (f200–490), range 37.5–43.0. One small step up of about 8% at f270–290 (camera), then flat 41.3 ± 0.3 |
| 497–543 | **keyed dim**: colour 0.29→0.12 (green 0.65→0.19) and width 1→0.48 | 43.4 at f499 → 37.8 f515 → **18.5 at f543** (−57%); grid light 1186 k → 333 k |
| 543–1801 | held as a **ghost** (colour 0.12, width 0.48) for 1,258 frames (about 42 s) | contrast about 18–24, the same as background texture. Grid light f1780 653 k vs f1810 533 k (after collapse), so the ghost is about 120 k, roughly 15% of the hold's grid-only light |
| 1801–1802 | width → 0 in one frame | ghost disappears in a single step |

### Where and how much it dims
1. **f176 → f184: −23%** (48.7 → 37.7) during the hold-in. The material is still brightening here, so the drop is geometric. The grid lifts off the tray to eye level and the camera ends low, so the lines go nearly edge-on and compress (see frames 176 vs 250: tray grid, then a thin band). This is the "contrast drops" Hadi saw right after the grid appears.
2. **f497 → f543: −57%** and **it does not leave**. A keyed dim to a ghost at background-level contrast lingers until f1801 and then vanishes in one frame. It reads as a grid that fades too fast and too early (by f520 it is already at 65%), with an invisible tail rather than an exit.
3. Between those two points the grid is steady (sd 1.3 on a 40 level). Apart from the camera step at f270–290, no dimming happens during the hold.

## Does it track arrow-shaft brightness? **Refuted for Unit 4.**
- Unit 4's grid is not drawn by the kit's `bake_objects`. It is drawn by the `opening/fast` CPU rasterizer with flat, hand-keyed material colours (prep-u4 README). The kit cap `luminance × alpha ≤ CAP × dimmest shaft` (`kit/origin_grid.py` l.78, `capped()`) is never applied.
- The data agrees:
  - In the hold (f191–497), grid colour keys are constant, and the correlation of grid contrast with shaft contrast is **−0.54**. The shafts vary 90–98 while the grid stays at 38–43.
  - At f140–200 the correlation is **−0.84**: the grid brightens while the shafts dim.
  - Only at f497–543 do they move together (**+0.97**), because both were hand-keyed to dim in the same window. The arrows turn grey: shaft contrast 95 → 43. That is coincident keying, not a cap.

## Edge levels (confirmed)
Right edge, over near-black background (about 2/255):
- **f176:** row 425 **46.6**, row 413 37.9, row 438 34.0
- **f491:** row 377 **56.0** (principal axis), row 368 47.8, row 399 35.1

The v4 review found 44.5/35.6/32.6 and 52.7/44.0/34.8. Mine run slightly higher because I take a 12 px column mean, but it is the same flag, confirmed. Lines stay lit at the frame edge, 34–56/255.

Left edge: f176 row 384 22.6, f491 row 264 21.1. These sit over brighter background (174–184), and the brightest rows at x>1268 (rows 241–244, about 48) are a static background feature present in both frames, not grid.

## What a constant per-event cap would change
- **For Unit 4, nothing by itself.** No per-frame cap exists here, so there is nothing to make constant. The two dims come from the camera/geometry (f176–184) and from deliberate keys (f497–543 dim-to-ghost, f1801 one-frame cut).
- The fixes are per-event choices:
  - **(a)** Either hold the colour through the drop as the grid goes edge-on (a small brightness lift f176–200 of about +25%), or accept it as geometry. It is a camera move, and the line contrast itself stays at 38–41.
  - **(b)** Replace the dim-to-ghost with a decision: hold at full colour until the narration leaves this space, then fade fully to zero (no 42 s ghost, no one-frame cut). Or, if a background reference is wanted later, make it a deliberate, visible variation rather than a residue at noise level.
  - **(c)** For the edge flag, fade only near the frame edge.
- **The prepared v4b edge fix dims the whole grid.** It keeps 71–74% of grid light at peak frames, so the hold level would drop from about 40 to about 29–30 contrast throughout. That is a new constant dimming of exactly the kind Hadi objects to. Do not ship it as prepared; fade only near the frame edge.
- **For Units 5–6 (kit grids):** there the cap is per frame against the dimmest visible shaft, so a grid's brightness does follow shaft changes during its hold. Fixing the cap per event (for example, the dimmest shaft over the event's whole window) would make those holds constant. I did not measure Units 5–6 here.
