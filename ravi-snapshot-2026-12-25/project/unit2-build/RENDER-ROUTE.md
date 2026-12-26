# Unit 2 render route (U2-RENDER-ROUTE, Dec 25, 2026 ~01:55 EST)

Research only; no Blender run (Unit 1 full render holds the slot).
Question: shipped Unit 2 (2748 frames, 91.6 s) came from the homemade C++ `fast`
compositor over Cycles plates. One production method (Hadi, Dec 24 23:33) says full
Cycles with the Unit 1 preset (`kit/render_preset.py`). What does that cost, and can
we render only changed stretches and splice into the shipped footage?

## Recommendation (decided from evidence)

**Render the rebuilt Unit 2 (GEN) in full Cycles, every frame, reusing only
evaluated-identical frames from within that same GEN render. Do not splice Cycles
frames into the shipped fast-compositor footage.** The shipped MP4 is a reference
for compare/look, never a source of frames. Expected slot time ≈ **4.1 h** at the
currently measured rate (range 2.6–4.1 h, see below), while Unit 3 rebuilds in code.

## The numbers

Rate: Unit 1 GEN render measured tonight ≈ **8.6 s/frame** (77 frames, 01:43:42–
01:54:44 EST, 2 threads, other workers running). Historical Unit 1 full-frame rate
is 5.5 s/frame (RENDER-SPEED §1, 238-frame log). Unit 2 itself is **unmeasured** in
Cycles (CYCLES-LEAN covered U3 12.2, U4 13.7, U6 10.1 s/f; U2 not opened), so both
rates are shown and a 4-frame benchmark is required before committing (below).

| Scope | Frames | @ 8.6 s/f | @ 5.5 s/f |
|---|---|---|---|
| Full unit, every frame | 2748 | **6.6 h** | 4.2 h |
| Distinct evaluated states only (reuse identical) | 1717 (62%) | **4.1 h** | 2.6 h |
| FA-J22 stretch only (f1682–1711) | 30 | 4.3 min | 2.8 min |
| Full unit if GEN keeps 2 view layers on every frame | 2748×2 passes | 13.1 h | 8.4 h |
| Distinct + Render Region on still spans (×0.36, U1-measured) | 1717 | 1.5 h | 0.9 h |

- Distinct-frame count 1717/2748 is from RENDER-SPEED §3 (sum of film.py runs).
  Caveat: that key read F-curves only (PIPE-UNIFY); remeasure with
  `kit/eval_state.frame_signature` on the GEN dump before relying on it. Reuse
  within one render is pixel-identical by construction — legitimate.
- Render Region ×0.36 is Unit 1's measured factor; Unit 2's camera pushes f1–59
  and dissolves move, so not every distinct frame is region-eligible. 1.5 h is a
  floor, not a plan, until measured on Unit 2 spans.
- **Two view layers is the trap.** (Count note, INV-U2-DRAFT-FIX: 297 faded objects + 297 `Clear plate` copies; in v1/FINAL only the walnut cover roll, 29 objects, still fades.) (Corrected 02:45: exits are shrinks now; the only remaining fade is the walnut roll, at most ~16 frames, so the second-layer cost applies to those frames at most.) Historically, Unit 2's alpha-dissolve exits used a second view
  layer + compositor (PREP.md); Units 3–4 pay 2× for exactly this (RENDER-SPEED §2).
  U2-DISSOLVE must deliver one layer except on actual dissolve frames, or the
  render doubles to 8.2–13.1 h. This is a build requirement, not a render choice.

## How many frames actually change under the rebuild?

Against FIX1 (scene data): FA-J22 changes f1682–1711 (30 frames); FA-J23/27 change
zero visible frames (desk words off-screen all unit, projection-checked). That is
the wrong scope — the Unit 1 lesson (REV-U1-COMPARE): scope is against the footage
actually reused, and the rebuild changes the renderer itself.

Against shipped `unit2-final/Unit-02-FINAL.mp4`, effectively **all 2748 frames
change in look**: node materials the rasterizer ignored, linked workshop set
(sign truth visible f1–9), dissolve mechanism, hide_render presence, and Cycles
shading/shadows/filter on every tray frame. Measured proof already on disk
(`unit2-ravi-v1/look-match.json`, f783 fast vs Cycles): kit look-match **FAIL** —
mean 1.29 (limit 1.5, pass), p99 30 (limit 12), 1.33% of pixels >24 levels
(limit 0.5). 98.5% of big differences are 1-px edges (Cycles 3-sample grain +
Blackman-Harris vs fast path's clean 4× box supersampling) and Cycles' shadow
penumbra is wider/softer (~2,100 px softly shadowed only in Cycles). 37 tuned
fast-path shadow settings all matched worse. The two looks are close, not equal.

## Why changed-stretch splicing into shipped footage is not legitimate

1. **Look step at every splice.** A Cycles stretch inside fast footage changes edge
   grain, filter character and shadow softness for its whole span, then steps back.
   Same environment (workshop/tray) must look the same (standards: environment
   ladder; shadow method differing within an environment is a defect). The f783
   numbers above are the measured size of that step.
2. **Colour.** Shipped Unit 2 is untagged = BT.601; new renders are tagged BT.709.
   `kit/encode.py` normalize (decode as 601, accurate-rnd flags, bias
   +0.24/0.00/+0.05 levels) fixes the matrix, but splicing then means re-encoding
   the whole unit once (generation loss on the reused 2718 frames) — stream-copy
   of mixed segments is exactly what U1-SPLICE-709 forbids. Normalize solves
   colour; it does not make fast frames into Cycles frames.
3. **The join to Unit 1.** Unit 1 GEN is full Cycles BT.709. Cutting to normalized
   fast-compositor Unit 2 keeps a renderer change at the unit boundary in the same
   workshop — the divergence one-production-method exists to remove.
4. RENDER-S1-U2 (held) planned exactly this splice via the tabletop path. Under
   the Dec 24 23:33 standard it is superseded; FA-J22 lands inside the GEN render.

## The professional route (what RENDER-U2 does)

1. **Benchmark first** (one admitted session after Unit 1's render, ~5 min):
   GEN/FIX1 frames f9 (push + sign), f783 (look-match frame), f1690 (FA-J22),
   one dissolve frame. Measure s/frame, one-layer vs two, and look diff vs shipped
   normalized. Replaces the 8.6/5.5 assumption with Unit 2's own rate.
2. Render GEN with `kit/render_preset.py`, resumable PNGs, evaluated-state reuse
   (distinct frames only), one view layer except dissolve frames, Render Region
   only on spans proven still-camera with pad ≥ glow radius.
3. Encode via `kit/encode.py` (tagged BT.709); joined Units 1–2 stream-copies
   only tagged segments. Dailies contact sheet to Hadi before the render finishes
   (first changed stretches), not after.
4. Closes RD-U2-NATIVE. GATE-U2-FRESH folds into the rebuild gate (PREP.md).

## If the slot time is unacceptable — Hadi's decision, not taken here

The only cheaper option is deferring native Unit 2: keep the locked shipped Unit 2
(normalized 601→709 for the join) in the joined film and re-render natively later.
That knowingly keeps a divergent renderer in a locked unit, against the
one-production-method standard, so it is Hadi's call with full context — not a
silent shortcut. Cost of deferral: FA-J22 stays unrendered and the U1→U2 look step
stays in every joined viewing until the native render happens.

## Sources

PREP.md (this folder); origin-grid/stability/render-speed/RENDER-SPEED.md;
origin-grid/stability/cycles-u56/lean/REPORT.md; origin-grid/stability/PIPE-UNIFY.md;
unit2-ravi-v1/look-match.json; kit/render_preset.py (LOOK_MATCH limits, FAST_PATH_RULE
superseded Dec 25); kit/encode.py (601/709 rule); section_zero_standards skill
(one production method, environment look, render scope vs reused footage).
