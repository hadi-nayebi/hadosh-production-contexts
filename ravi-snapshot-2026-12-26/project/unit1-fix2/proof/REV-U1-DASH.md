# REV-U1-DASH — method review of U1-DASH-METHOD (Dec 25, 2026)

**Verdict: right way.** (Replaces REV-INV-U1 rows A033–A044 "unsure"; FIX1's 12 per-dash objects = shortcut.)

## What was judged
- `kit/ink_dash.py` — node group `SZ Ink Dash` + `make_stroke()`; pure-Python mirror `pattern()`.
- `unit1-fix2/spec/u1-dash-strokes.json`, `unit1-fix2/u1_dash_stroke.py`, `proof/u1-dash-stroke-proof.json`.

## Independent research
- Case: printed ink on a flat card, card and camera still while the dashes are on screen (dump-fix1: card matrix identical f700/f1016, camera static, camera keys only f1300–1357). So dashes belong in card space (scale with the card like ink), not FA-J32 screen-constant dashes.
- Blender 4.3 has no dash option for curve objects. The procedural way is Geometry Nodes on one stroke curve: Duplicate Elements (Spline domain, Duplicate Index per copy) → Trim Curve in Length mode with per-spline Start/End fields → Curve to Mesh. Sources: Blender 4.3 manual, Trim Curve node (Length mode; Start > End gives a single point, so zero-length dashes must be deleted first — the build does this); Duplicate Elements node (Blender commit 120f16fa1f); Curve to Mesh node.
- Draw-on by one Reveal value on the stroke = one control for one stroke, the professional pattern (same as a trim-path / build reveal). Replaces 12 objects / 24 keys with 2 objects / 4 keys.

## Proof check
- Reran `python3 unit1-fix2/u1_dash_stroke.py`: PASS, output byte-identical to the stored proof.
- Projection constants in the proof (camera at (0,−11,8.3), look direction, card at (1.42,−2.03,0.003) rotated −0.032 rad, 35 mm / 36 mm sensor) checked against the evaluated matrices in `proof/dump-fix1.json` at f700 and f1016: they match.
- Steady dash ends move ≤1.66 px, chord→arc ≤0.15 px; fit residual ≤0.00035.

## Conditions (carried into INV-U1-RECHECK `checks`)
1. `apply()` only asserts vertex count > 0. The build session must count mesh islands per stroke: 0 at f663/667, 6 at f674/f678 and f1000.
2. Tube look: FIX1 dash = 32 verts / 20 faces; new uses Curve Circle resolution 12 + caps. Read FIX1 `bevel_resolution`/`use_fill_caps` before deleting, match ring count and caps, assert.
3. Pixel check of the card box f663–1113 against FIX1 (steady ≤2 px, shading within kit look-match).

## Picture change for Hadi's watch
Draw-on f663–678 changes from dash-by-dash eased fills to one even pen sweep (start/end frames identical, tip differs ≤7.8 px on single in-between frames).
