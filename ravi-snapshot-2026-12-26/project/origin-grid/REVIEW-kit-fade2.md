# Review: kit grid fade, second pass (Hadi, Dec 23 19:50 — "disappear and fade out not sharply end")

Read on paper, no Blender, about 20:38–20:44 EST, against `origin-grid/REVIEW-fade.md`.
State read: `kit/origin_grid.py` as saved 20:32 EST, `kit/ORIGIN_GRID.md` as saved
20:13 EST. The grid prep bake was still finishing; if either file changes after
20:32, this review does not cover the change.

## 1. Alpha, width, masks — fade-to-zero PASS; "per-vertex" FAIL as worded; masks FLAG

**Alpha is not per-vertex. It is still a staircase, but a fine one.**
`light.Renderer` has no per-vertex alpha (geometry is xyz + faces, material is the
object colour), and the kit says so in its own comment (`FADE_SEGS`, line 43).
What it does instead:

- Brightness factor is 1 inside oval radius 0.35 and smoothsteps to exactly 0 at
  the oval edge (`FADE_START = .35`, `fade_of_rho`), so the fade covers the outer
  65% of the oval radius — wider than the outer ~50% the first review measured.
- Each side of each line is cut into 96 constant-alpha pieces at equal brightness
  steps (`_segments`). Adjacent pieces differ by exactly a0/96 of the line's peak
  factor — 1.04% for a principal axis (a0 = 1), less for offset lines (x+7:
  a0 = 0.10, step 0.10%; y+11: a0 = 0.049, step 0.05%). The last piece is alpha 0,
  so the line ends at zero, not at a small step down to nothing.
- At the peak contrasts measured in the first review (65–116/255), a 1.04% step is
  about 0.7–1.2/255, under the 2/255 limit. The soft-edge self-test
  (`origin-grid/selftest-softedge/results.json`, run 20:19 EST) agrees on its own
  terms: worst step in the outer 15% of the half-length 1.75/255, worst end
  0.03/255, `h_pass` true.
- Two caveats. That self-test ran at 20:19, before the kit file's 20:32 save, so
  it is not proof of the file as it now stands; re-run it on the final kit before
  the Unit 5/6 renders. And the same results report `outer_step` up to 5.51/255
  over the wider outer zone (raster ripple on a 1.5 px line, per the first
  review) — reported, not gated. The staircase is below the step limit where it
  is measured; it is not continuous, and nobody should describe it to Hadi as
  per-vertex.

**Width tapers to zero at the tip: PASS.** `segment_mesh_data` sets each ring
radius to `taper(along, off, x)` = `(1 − (x/EX)² − (y/EY)²)^1.48`, which is
exactly 0 at the oval edge. The old 1.0 px floor (`MIN_LINE_PX`) is gone. The
only floor left is `max(taper, 1e-4)` in normalised units — a radius factor of
0.0001, i.e. a ten-thousandth of the 0.75 px half-width. Invisible, no blunt
cap; the doc's "no width floor" is true to the eye and false only in the fourth
decimal. Tip segment radii measured from the code: 0.0223 → 0.0011 → 0.0001
across the last piece, on top of alpha already at a0/96 → 0. Width and alpha
dissolve together.

**Masks ramp everywhere along a line: FLAG — the function runs everywhere, but
the inner pieces are too coarse for the ramp to be smooth there.**
`soft_masks` is applied to all 200 pieces of every line in both adapters
(`bake_objects` and `stage_draw`), spreading any masked piece's value linearly
over `MASK_RAMP = .55` normalised units. In the fade zone, where pieces are
0.01–0.10 units long, that works: a fully masked piece mid-fade gives a maximum
adjacent step of 0.037 in mask factor. In the inner region there are only
4 pieces per side (`INNER_SEGS = 4`); on the principal X line each is 0.228
units long, and a single fully masked inner piece softens to
1.0, 0.83, **0.41, 0, 0.41, 0.83, 1.0** — adjacent steps of 0.41 in mask factor,
about 40% of the line's peak contrast appearing or disappearing at one piece
boundary in the middle of the line. That is the sharp mid-line cut the first
review flagged, reduced from a full step to a 0.41 step, not removed. It needs
a label card or arrowhead to sit near the middle of an inner piece while its
neighbours clear the card, so it may not occur in Units 5–6 — but nothing in
the kit prevents it, and the doc's "never as a hard cut" overstates it. Fix
options for the builder: more inner pieces (the object count is already
7,726), or subdivide only where a mask boundary falls. Also note the ring
pieces and Z dashes get label/head masks with no `soft_masks` pass at all: a
card covering part of one dash dims the whole dash while its neighbour stays
full.

## 2. `kit/ORIGIN_GRID.md` — counts and fade rule PASS, two small overstatements FLAG

- Object count is exact: 38 lines (15 parallel to X, 23 parallel to Y) × 200
  pieces (96 fade + 4 inner per side) = 7,600, under 38 parent empties, plus
  64 ring pieces, 23 Z dashes (13 positive, 10 negative) and 1 head =
  **7,726 objects**, as the doc states. The self-test's `grid_objects: 7688`
  counts mesh objects only (7,726 − 38 empties); the doc could say so to stop
  the two numbers looking like a disagreement.
- The fade rule is stated, with Hadi's words and the date: brightness 1 inside
  35% of the oval radius, smoothstep to exactly 0 at the edge, width to zero at
  the tip, 96 constant-alpha pieces per side because the renderer has no
  per-vertex alpha, last piece 0, masks ramp 0.55 units, Z ruler ticks kept
  blunt on purpose. All of that matches the code constants.
- FLAG, wording only: "neighbouring pieces differ by peak/96" — the step is
  a0/96 of the line's peak *factor*, then multiplied by the capped line alpha;
  "peak" needs that reading. And "never as a hard cut" for masks is stronger
  than §1 above supports in the inner region.

## 3. The dashed Z ruler's blunt ticks — right for a ruler, but it is Hadi's call

In the code the computer-environment Z axis is 23 rod dashes of constant radius
(`rod_mesh_data` radii [1, 1], half-width 0.9 px), constant alpha along each
dash (weight 0.95 positive side, 0.57 negative), blunt flat ends on every tick,
no cone head, and the axis itself ends at the last tick (1.09 L positive,
0.94 L negative). Nothing about it fades except the whole-axis alpha ramp on
exit. That is deliberate: it copies the dashed speed-axis ruler Units 5–6
already use inside the computer, and a ruler's ticks are measurement marks —
their blunt ends are what make them read as ticks rather than as line
fragments. Hadi's 19:50 words were about the grid's rough edges, and the grid
lines now dissolve; whether "fade out, not sharply end" also covers the ruler
ticks is a vocabulary decision only he can make, because fading the ticks
would set this axis apart from every other computer-space axis in the same
scenes. Exact question for Hadi:

> **Unit 5, about 0:55–0:58, "Or bend them at the local origin."** The grid
> opens at the bend point and pulses on "local". On screen now: the aqua grid
> lines dissolve away at their edges exactly as you asked, and through the
> origin stands the dashed pale-yellow speed ruler, the same dashed axis
> style Units 5 and 6 already use inside the computer. Each tick of that
> ruler ends bluntly, like the marks on a real ruler, and the ruler itself
> ends at its last tick with no arrowhead. The same ruler appears again in
> Unit 5 at "toward the local origin" (about 1:37) and in Unit 6 on
> "dimensions" (about 0:18).
> **A — Keep the ticks blunt.** The grid lines fade; the ruler stays a ruler,
> identical to the dashed axes already in these scenes.
> **B — Fade every tick's ends too,** so nothing in the grid ends sharply.
> The ruler would read softer and less like a scale, and to keep one axis
> look inside the computer we would fade the existing dashed axes in Units 5
> and 6 the same way.
> **C — Keep each tick blunt, but dim the far ticks** so the ruler as a whole
> dissolves at its ends while every tick stays a tick. This grid ruler would
> then differ slightly from the scene's own dashed axes nearby.
> **I recommend A.** Ticks are marks, not lines; their blunt ends are the
> vocabulary, and the same axis look everywhere inside the computer is your
> own consistency rule. The lines you objected to — the grid itself — now
> fade to nothing.

## Verdict

- Fade profile and width taper: **PASS** — alpha smoothsteps to exactly 0 over
  the outer 65% of the oval, last piece 0, width to zero at the tip, no
  visible floor or cap.
- "Continuous per-vertex alpha": **FAIL as a description** — it is 96
  constant-alpha pieces per side, steps of 1.04% of peak factor, because
  `light.Renderer` cannot do per-vertex alpha. Functionally under the step
  limit where measured; re-run the soft-edge self-test on the final kit file
  (the 20:19 run predates the 20:32 save) before the Unit 5/6 renders.
- Masks: **FLAG** — `soft_masks` runs on every piece, but inner pieces are
  coarse enough that a mask boundary there steps 0.41 of peak contrast at one
  boundary; ring and Z masks are not softened at all.
- `kit/ORIGIN_GRID.md`: **PASS** on counts (7,726 = 7,600 pieces + 38 empties
  + 64 ring + 23 dashes + 1 head) and on stating the fade rule; **FLAG** two
  wordings ("peak/96", "never as a hard cut").
- Z ruler blunt ticks: **FLAG for Hadi**, question above, recommendation A
  (keep blunt; ruler vocabulary, consistent with Units 5–6 computer axes).
