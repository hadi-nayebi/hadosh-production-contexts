# kit/fonts — overlap-merged fonts and the desk-word repoint recipe (FA-J23, Dec 24, 2026)

## Why
Blender fills text **even-odd**. Fraunces Bold builds most letters/digits from overlapping
same-winding or self-crossing contours, so every overlap renders as a hole (Hadi screenshots
#1–3: `WORDS`, `1, 2, 3…`). See `origin-grid/stability/F2-FONT-SCAN.md`.

## Files
| File | What |
|---|---|
| `Fraunces_700Bold.ttf` | original (md5 0c859ce19af0584bccfc6941addedf34), copied from the packed scene fonts |
| `Fraunces_700Bold-merged.ttf` | overlaps removed (md5 19afd3080c4ac2247e95e9e974da0022) |
| `merge_overlaps.py` | builder + check (needs `~/workspace/tools/fontenv/bin/python`, fontTools 4.69.1 + skia-pathops) |
| `fraunces-OFL.txt` | licence |

Build check (fontTools + pathops, every glyph U+0020–U+2265):
- before: glyphs whose even-odd fill ≠ nonzero fill: `#$&*+23456789<>@ABEFHKMNPQRVWXYZ^abdefghkmnpq…`
- after: **none**.
- shape kept: nonzero-fill XOR between old and new ≤ 0.03% of em² per glyph (integer re-rounding only).
- advance widths identical for every glyph (0 differences); GPOS kerning untouched → text layout, word width and
  positions are unchanged. Only 2 left-side-bearings differ (recomputed bbox).

Lora/Oswald/DM Mono/Workshop Serif need no merge for any body used in Units 1–6 (F2).

## Repoint recipe (any scene carrying the desk words — Units 1–4)
Run in Blender 4.3.2 under the render-slot lock (`flock render-slot/blender.lock`, `-t 2`), on a COPY saved as a new file:

```python
import bpy, os
MERGED = os.path.expanduser('~/workspace/projects/section-zero-blender/kit/fonts/Fraunces_700Bold-merged.ttf')
new = bpy.data.fonts.load(MERGED, check_existing=True)
old = [f for f in bpy.data.fonts if f is not new and os.path.basename(f.filepath) == 'Fraunces_700Bold.ttf']
assert old, 'no Fraunces Bold datablock'
hit = []
for ob in bpy.data.objects:
    if ob.type != 'FONT': continue
    for slot in ('font', 'font_bold', 'font_italic', 'font_bold_italic'):
        if getattr(ob.data, slot) in old:
            setattr(ob.data, slot, new); hit.append((ob.name, slot))
# expected per unit: B001 | Words | enamel/sides, B003 | First numbers | enamel/sides  (slot 'font')
assert {n for n, s in hit if s == 'font'} >= {'B001 | Words | enamel', 'B001 | Words | sides',
        'B003 | First numbers | enamel', 'B003 | First numbers | sides'}, hit
new.pack()                      # keep scenes self-contained
bpy.ops.wm.save_as_mainfile(filepath=NEW_PATH)   # never overwrite the delivered/locked file
```
Nothing else changes: same body, size, extrude, bevel, offset, materials, keys.

## Proof (code, no render)
`fonts/prove_fill.py` (Blender): for each repointed object, evaluated-mesh **front-cap area** vs the
pathops nonzero area of its glyph string at the object's size. Faulty font: ratio < 1 (holes);
merged: ratio = 1.000 ± 0.002, and the mesh bbox is identical to the old one (layout unchanged).
Units 1–2 results are recorded in this lane's report; Units 3–4 run the same script.


## Border offset → bevel (FA-J27) — ENGLISH and NUMBERS (proven on Unit 1, Dec 24, 2026)
Cause (`origin-grid/stability/ENGLISH-WEDGE.md`): the brass lip / sides layers widen the letter with curve
`offset` > 0; Blender's offset fill spills a filled wedge into concave counters (the cream wedge in the N).
Fix: move the border width into `bevel_depth` (a true ring), keep every front plane:

| Object | offset | bevel | extrude | loc z |
|---|---|---|---|---|
| `B002 \| English \| brass lip` | 0.018 → 0 | 0.002 → 0.020 | 0.008 → 0 | 0.07204 → 0.06204 |
| `B002 \| English \| sides` | 0.0195 → 0 | 0.005 → 0.0245 | 0.065 → 0.0455 | 0 |
| `B001 \| Numbers \| brass lip` | 0.024 → 0 | 0.002 → 0.026 | 0.008 → 0 | 0.07625 → 0.06025 |
| `B001 \| Numbers \| sides` | 0.026 → 0 | 0.005 → 0.031 | 0.065 → 0.039 | 0 |

Rule in code: ring = offset + bevel; bevel ← ring, offset ← 0; if extrude+bevel ≥ ring keep loc and set
extrude = extrude + bevel − ring, else extrude = 0 and loc z = old front plane − ring.
Look change: the cream ring is now a rounded bevel slope instead of a flat ring (same width, same outer edge).

## ONE SCRIPT for J23 + J27 (use it for Units 3 and 4)
`fixes-u12/fix_u12.py` does the repoint, the offset→bevel move, asserts the old values first, measures
before/after and saves a NEW file only if every assert passes:
```
flock -w 900 render-slot/blender.lock blender -b <scene.blend> -t 2 --python fixes-u12/fix_u12.py -- 3 <NEW.blend>
```
(unit arg 3/4: the Unit 2 B016 timing step is skipped; add `--dry` to measure without saving.)
Output line `RESULT{json}`: per word and layer `far_cells` (coverage beyond the allowed ring), `holes_in_glyph`
(enamel interior not covered), `front_z`, `bbox`.

Unit 1 proof (dry run on the locked scene, raster 0.004 u cells):
| Word / layer | before far / holes | after far / holes |
|---|---|---|
| WORDS enamel | 897 / 308 | 0 / 0 |
| 1, 2, 3… enamel | 214 / 130 | 0 / 0 |
| ENGLISH brass lip | 619 far | 0 |
| ENGLISH sides | 513 far | 0 |
| NUMBERS brass lip / sides | 58 / 31 far | 0 / 0 |
Front planes identical to 1e-5 on all 10 layers; brass/sides bboxes identical (ring width unchanged);
Fraunces word bboxes move ≤ 0.0006 u (merged outline re-rounding).
