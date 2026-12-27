# Unit 4 grid fade — prep (scratch only)

Hadi, Dec 23 19:50: the grid "has to disappear and fade out not sharply end". Unit 4's speed-reference grid
(36 `B037 | Parallel to …` lines + 2 principal axes, scene `unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend`)
ended at a hard, jagged oval. This folder fixes it on copies only. Nothing in `unit4-ravi-v2/` was changed.

## What the grid actually is (measured)
- Unit 4 is not rendered by Cycles. `render.py 4` → `opening/film.py` → `opening/fast`, a CPU rasterizer,
  2×2 supersample, one flat colour per material, no per-fragment alpha, over Cycles backdrop plates.
  So a fade needs a small renderer change as well as a scene change.
- Lines: 22 along local Y at x = ±0.279k (ribbons in XY), 14 along local X at y = ±0.293k (ribbons in XZ),
  parented to `B037 | Suspended XY`. Old width taper `fall^1.48`, `fall = 1-(x/3.36)²-(y/2.35)²`.
- **On screen frames 77–1802, not 57–543** (scale 0 at f76 → 1 at f106, 0.48 from 543, collapse 1801–1802).
  A range render therefore covers 77–1802 = 1726 of 1962 frames.

## The fix
- `apply_fade.py` writes a per-vertex POINT float attribute `fade` = kit profile
  (`kit/origin_grid.py`: `1 - smoothstep((rho-0.5)/0.5)`, rho = oval radius, EX 3.36 / EY 2.35),
  plus Attribute→Mix(Transparent, Glow) nodes so native Cycles matches. Principal axes subdivided to 49 rings,
  fade on their own extent. Asserts key times and key values unchanged: **1659 curves / 47668 keys,
  sha 0e768c4a…** (same counts as CHANGES.md).
- Width taper stops at rho = 0.5 (width held beyond it, brightness alone goes to zero). Reason: in a 2×2-sample
  pass a ribbon thinner than the sample spacing drops out in one step — that drop-out is the hard end.
  Width inside rho 0.5 unchanged (max change 2.2e-10). The kit grid does the same (widths held, alpha fades).
- `fast-new/{raster.cpp,__init__.py}`: optional per-vertex alpha from the `fade` attribute. Faces with any
  vertex below 0.999 draw into a translucent overlay (nearest sample, no depth write) and blend over the opaque
  result in linear light. Pixels with no overlay use the unchanged formula, so nothing else in the frame moves.

### Two side effects to tell Hadi
1. **Lines are wider through the fade zone than in delivered Unit 4** — the old taper thinned them to nothing at
   the oval edge; now the width holds from rho 0.5 out and only the brightness fades. That is what stops the
   ends dropping out in one step, but the outer grid does read slightly heavier before it disappears.
2. **The outer lines dim twice** — they were already dimmer (shared materials, thin taper) and now also carry
   the oval fade (peak fade 0.16 for the ±2.051 size lines, 0.08 for the ±3.069 history lines), so the grid
   reads a little smaller and dimmer than delivered Unit 4.

## Proof
`proof/` — before/after f176 and f491 side by side (+ `-small`, `400-*`), 3× labelled crops of line ends
(`crop3x-*`), and grid-light-alone difference crops (`diff-crop3x-*`). Before frames validated against the
delivered v3 mp4 (mean diff 1.73 / 1.76 = encode noise).

`check_grid.py` measures the grid alone (fade review, Dec 23 20:10): frame with one line family minus frame
without the grid, integrated across ±4 px of each line, smoothed over 7 px, occlusion stretches excluded
(grid-only vs full-scene difference). Numbers in `check-grid-before/after.{txt,json}`:

| | f176 before | f176 after | f491 before | f491 after |
|---|---|---|---|---|
| on-screen line ends | 54 | 54 | 54 | 54 |
| worst end level, last 5 px (limit 3/255) | 96.2 | **2.72** | 101.4 | **2.76** |
| ends above 3/255 | 3 | **0** | 3 | **0** |
| oval-edge boundary, max level | 2.79 | 2.84 | 3.79 | 3.30 |
| oval-edge boundary, max step | 1.66 | 1.01 | 1.99 | 1.65 |

The 2/255 per-pixel step limit is **not** met as a blanket number, before or after (median worst step per end
2.4–3.1, worst 10.8 / 12.4, identical before and after): the large steps sit 60–450 px inside the line where it
crosses the ellipse ring, the axes and the boats, and at the far end the depth lines are compressed into a few
pixels by perspective, so their brightness necessarily changes faster than 2/255 per pixel. What the fade
changes is the end itself: every end now reaches ≤2.76/255 instead of stopping at up to 101/255, and no contour
forms along the oval edge. Judge the ends from `proof/diff-crop3x-f176.png`.

## Apply to the real scene
`u4_v4_fade.sh PROJECT OUTDIR [GA GB] [steps…]` — patch (backs up `opening/fast` to `fast.bak-pre-fade`),
apply (v3 → `Picture-04-Ravi-v4.blend`, v3 untouched), render 77–1802, splice (v3 1–76 + new + v3 1803–1962,
kit CRF 15, audio stream-copied from `deliver/Unit-04-Ravi-v3.mp4`), verify (1962 frames, audio hash, seams).
Exits 75 when the Blender slot is busy; rerun, it resumes. Rehearsed end to end on a throwaway copy of the project with GA–GB = 77–84 (copy deleted afterwards,
output in `rehearse-out/`): patch applied with backup, `FADE OK 36 lines 20 materials 1659 curves 47668 keys`,
v3 hash unchanged, 8-frame render through `render.py 4`, splice 1962 frames, audio stream-copy hash identical
to v3 (`2702e8b4…`), frames outside the range differ from v3 by encode noise only (mean 0.64–0.69).

**Flags:** (a) the Cut 17 package's copy of `opening/fast` needs the same patch or a package rebuild brings the
hard ends back; (b) the B040 photo (captured f697, Unit 4 inset + Unit 5 photo 02) shows the grid and needs
re-exposure if this look is adopted (f697: 7489 px change by >8); (c) the tray grid is hidden at f176/f491 and
is not touched.
