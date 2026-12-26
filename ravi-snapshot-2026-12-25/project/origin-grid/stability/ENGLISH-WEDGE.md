# ENGLISH wedge — measured cause (Dec 24, 2026)

Read-only. No scene saved, nothing rendered. Blender 4.3.2, one run at a time under
`render-slot/blender.lock`, 2 threads. Scene: `unit1-final/Atelier-Ravi-FINAL.blend`
(Unit 1 locked final; ENGLISH is full-size around f271–331, scale 0.0001 outside
roughly f241–361).

## Answer in one line

The cream wedge in the N is the **brass-lip layer showing through the N counter**,
because that layer (and the sides layer behind it) is built with Blender curve
**`offset` > 0**, and Blender's offset fill spills a filled triangle into the
counter at the concave stem/diagonal junction. It is not the font (F2: Lora N is
one clean contour), not bevel, and not layering order. Merging font overlaps (J23)
will not change it.

## The stack (measured in the scene)

| Layer | Font | offset | bevel | extrude | loc z | Material |
|---|---|---|---|---|---|---|
| `B002 \| English \| sides` | Lora Bold | **0.0195** | 0.005 | 0.065 | 0.000 | dark navy |
| `B002 \| English \| brass lip` | Lora Bold | **0.018** | 0.002 | 0.008 | 0.072 | gold/cream (0.947, 0.658, 0.258) |
| `B002 \| English \| enamel` | Lora Bold | 0.000 | 0.001 | 0.009 | 0.093 | dark teal |

Front planes (loc z + extrude + bevel): sides 0.070, brass 0.082, enamel 0.103.
The enamel face is the true glyph (offset 0). The brass layer sits behind it,
expanded by offset 0.018 so a cream border rings each letter. In the N's lower
counter the enamel has no material, so whatever the brass layer's filled outline
does there is what the viewer sees — and its fill includes a wedge.

## Proof (evaluated-mesh front-face coverage, local text coords)

Rasterised the front faces of each layer (700×140 over the word): brass covers
the lower N counter in a triangle widening downward from the stem/diagonal
junction — the wedge in Hadi's screenshot #2, same shape and colour.

Isolated test, fresh `N` / `ENGLISH` text objects, same font and settings,
counting covered cells farther than 0.035 units from the true glyph
(a correct border ring never reaches that far into a counter):

| Variant | Far-from-glyph cells |
|---|---|
| offset 0, bevel 0.002 | **0** |
| offset 0.002, bevel 0.002 | 456 |
| offset 0.004, bevel 0.002 | 456 |
| offset 0.009, bevel 0.002 | 1,542 (N alone) |
| offset 0.018, bevel 0.002 (actual brass) | 1,616 (N alone) |
| offset 0, bevel 0.010 | **0** |
| offset 0, bevel 0.018 | **0** |
| offset 0, bevel 0.024 | 1 |

So: any offset > 0 creates the wedge (even 0.002 — the filled triangle is a
fill artefact at the concave corner, not the border growing until counters
close; the N lower counter is ~0.22 units wide at the baseline, far wider than
2×0.018). Bevel alone, at any width up to 0.024, creates none.

## Similar cases (same construction, checked the same way)

- **`NUMBERS`** (Oswald): brass lip offset 0.024, sides offset 0.026 →
  **346 far cells** — same wedge fault, in whichever counter it lands.
  Needs the same fix.
- **`WORDS`** and **`1, 2, 3…`** (Fraunces): offset 0, bevel 0.012 sides →
  **0 far cells**. Their holes are only the Fraunces contour fault (J23).
- Units 2–4 carry the same desk-word objects with the same extrude/bevel
  (F2 appendix); offset values there were not re-read — the build job must
  assert them before editing. Unit 1–2 are locked: this fix is part of the
  same Hadi decision as J23, and can ride in the same scene edits, with its
  own proof.

## Objectively correct fix

The border's job is a cream ring of known width behind the enamel face.
Offset is the wrong tool (its fill is not a true polygon buffer); bevel
expansion is a true ring. So, per layer, **move the border width from
`offset` into `bevel_depth`, keeping every plane and the ring width unchanged**:

- ENGLISH brass lip: offset 0.018 → **0**, bevel 0.002 → **0.020**
  (max outline expansion stays 0.020), extrude 0.008 → **0**, loc z
  0.072 → **0.062** (front plane stays 0.082, back plane stays 0.062−0.020=0.042… 
  check against current back plane 0.072−0.010=0.062 and adjust loc z so the
  front plane is exact; the back is hidden inside the sides layer).
- ENGLISH sides: offset 0.0195 → **0**, bevel 0.005 → **0.0245**,
  extrude 0.065 → **0.0455** (half-depth stays 0.070, planes unchanged).
- NUMBERS brass/sides: same move (0.024/0.026 offset → bevel 0.026/0.031,
  extrude/loc z adjusted to keep front planes).
- Enamel layers untouched.

One honest visual difference: the cream ring becomes the bevel slope instead
of a flat front ring, so it shades as a rounded lip rather than flat cream.
That matches the layer's name ("brass lip") and the sides already read that
way, but it is a look change to confirm on one proof frame. If Hadi wants the
flat ring kept, the fallback is a true buffered outline (fontTools +
pathops union/offset) built as a mesh — more work, same proof.

**Code proof before any render** (per Hadi's Dec 24 20:28 rule): re-run the
coverage raster on the edited scene — far-from-glyph cells = 0 for ENGLISH
and NUMBERS; border ring width in projection = 0.020/0.0245 (ENGLISH) as
now; front planes of all three layers unchanged to 1e-4; enamel coverage
bit-identical. Then one proof frame at f~300 beside screenshot #2.
