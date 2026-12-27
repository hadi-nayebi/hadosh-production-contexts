# W2 · Unit 3 · speedboat-arrow shimmer on "perpendicular" (orig. frame 3976)

**Deliverable:** `apply.py` (run on a fresh copy of Picture-03-Ravi-v1.blend; saves in place; second run is a no-op), `touches.json`, `verify.py` + `verify.txt` (ALL PASS), `verify_diff.txt`.

## What it does
- Same band as Unit 1's `B007 | Numeral glint`: strength = MapRange(|pos − c|, 0..0.143 → 1.48..0.36, clamped), c Bezier −0.22 → 1.22 over 3966 → 3986 (c = 0.5 on 3976 = mid-shaft). Emission colour = the arrow's own keyed Bounce colour (0.503, 0.063, 0.014 at that time).
- Unit 3 renders through `opening/fast`, which reads only flat Body/Bounce colour + Bounce strength per material (a 'Glow' node would replace the diffuse entirely, so not used). A node-graph band is invisible there (my first build rendered pixel-identical to v1). So the shaft mesh is cut into 24 rings along its length (shape unchanged), each ring gets its own copy of `Map | speedboat | line` + own action, and the band formula is baked into keyed Bounce strength (3965–3987, linear). The arrowhead gets one copy keyed at its centre (pos 1.053), so it lights last (peak 3982).
- Along-shaft axis verified by evaluation: local Z / Generated.Z runs origin (0) → tip (1, 0.005 from Head | speedboat); Generated.X runs across the 0.018 thickness, so the brief's "Generated.X" would have been wrong for this mesh.
- Pin (`Porcelain pin.090`) and `B035 | Copper line` keep the original material.

## Checks (code only)
- 0 existing F-curves changed; 225 added, all on the 25 new materials; only mesh changed = Shaft | speedboat (32→400 verts); only assignments changed = shaft + Arrowhead.013.
- Every strength exactly 0.36 outside 3967–3985 → those frames identical to v1 (splices cleanly at 3960 / 3992).
- Peak travels origin → tip monotonically, arrowhead last; each channel one rise, one fall, 0.36..1.48 (no blink/overshoot).
- Fast-renderer formula: peak emission (0.662, 0.083, 0.018) vs base (0.181, 0.023, 0.005), ~3.7× for ~3 frames per ring.

## Render (coordinator)
Frames 3960–3992 (orig. numbering). Changed frames 3967–3985. No before/after PNGs: per-item renders were cancelled by Hadi at 04:39.
