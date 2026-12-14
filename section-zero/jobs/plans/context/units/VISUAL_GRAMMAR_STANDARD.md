# Visual grammar + choreography standard (all units)
Source: Hadi, main chat 2026-12-14 04:06 EST, after stamping Unit 5 v6f visuals:
"the visual grammar that you developed in this, this is good. So you have to maintain this kind of visual grammar throughout the rest… The visual choreography and visual grammar is what we are developing for all of our units." Adjustments allowed while building.

Reference: plans/context/units/unit-05/unit-05-storyboard-v6f.pdf (sha256 260bd1fb…) + its VISUAL_NARRATION, together with approved Units 1–4.
Every unit PDF from Unit 6 on (and Unit 5 v7) is built and fresh-checked against this grammar:
- one continuous camera move per idea, single speed, no broken-up moves (entering the computer = dot grows into the first captured image);
- objects turn into their abstraction on screen (arrows extracted/redrawn from the image, background drops away, no flips);
- recurring markers keep one look across units (phantom-origin marker U5 B054/B056 = U10 B088.3);
- pull back to show scale, then push in for detail;
- words land with their picture (boatness lands as the last wire diagram passes top-centre);
- material progression: stickers → 3D → refined/glass → wireframe inside the computer.
Fresh checks score a panel OFF if it breaks this grammar without a stated reason.

## Per-view arrow rule (Hadi 2026-12-14 14:26, Unit 6 v4 review)
- **Local-space views** (any 13-arrow local map: boat map, house map, every return to a local map) — every concept arrow is a STRAIGHT line that STARTS AT THE LOCAL ORIGIN. No bend, no offset start.
- **Global / fourth-dimension view only** (ARC-6 "Fan + 4th dimension", plans/context/HADI_ARC_20261211-1635.md) — arrows may LOOK bent ("Arrows look bent in this view; really straight, all continuing together"), with dashed origin-to-origin lines, fan and halo.
- Every panel, beat and JSON layer declares `view: local | global`. Default when absent = local.
- **Mechanical check** (geometry, JSON/Blender seed data): for `view: local`, each arrow's shaft polyline has max perpendicular deviation from the origin→tip chord ≤ 1% of its length, and its start point is within 0.5% of the length from the local origin. Bezier/bend parameters ≠ 0 on a local view = error. For `view: global`, a bend is allowed only when the beat is marked ARC-6. Fresh checks on panels (image-only) score a local panel OFF if any arrow visibly curves or starts away from the origin.

## Local-map ground grid (Hadi 14:26 item 2)
- A local view shows at least the XY plane as a grey grid centred on the local origin. The grid fades with distance on a soft falloff (no sharp edge), so the origin reads as a 3D centre point with space around it.
- **Mechanical check**: grid opacity/emission at the origin > 0; at radius R_fade it is 0, with a monotonic decrease and no step > 10% between adjacent rings. The grid lies in the plane z = 0 of the local frame.

## Palette + line weights: axes vs grid vs concept arrows (Hadi 14:26 item 3)
They must never be confused. They differ in BOTH colour family and thickness:

| Element | Colour | Thickness (relative to concept-arrow shaft radius r) | Head |
|---|---|---|---|
| Concept arrows (boats, houses, concepts) | saturated per-word colours from the unit colour map, lit, glowing | r (reference, ~0.03 scene units) | cone, radius 3r |
| Axes (the chosen 3 properties) | cool white-grey (≈ #BFCCE6), low glow, unlit-looking | 0.4 r | small cone, radius 2.5×0.4r |
| Grid lines | neutral mid grey (≈ #6B707F), fading out with distance | 0.12 r | none |
| Dashed origin-to-origin / leaders | the colour of what they connect, at 60% | 0.25 r, dashed | none |

- No concept-arrow colour may sit within ΔE 20 of the axis or grid grey (CIE76 on sRGB→Lab).
- **Mechanical check**: radius ratios concept : axis : grid = 1 : 0.4 : 0.12 (±15%). Grid and axis colours have saturation ≤ 0.2 (HSV); concept colours have saturation ≥ 0.45. Pairwise ΔE ≥ 20 between the axis grey, the grid grey and every concept colour.

## Device / UI objects in the scene (Hadi 14:26 item 4)
- A device that changes the view (Unit 6 slot machine B059.1/B060) appears in space the camera opens for it. The camera shifts slightly on the line that introduces the device, so the device sits on the right third, never over the arrows and never as a flat grey strip on top.
- Its look is picked by Hadi from a lettered option collage (unit-06/SLOT_OPTIONS_collage.pdf).
- **Mechanical check**: the device's screen-space bbox does not intersect the bbox of the local-origin arrow set, and its centre x ≥ 0.6 of the frame width.
