# Unit 10 storyboard — image prompts / render specs

Written before any render or image call (Ravi, UPDF-MATCH-U10V1 row 11772, 2026-12-13 04:40 EST).

v1 uses **no image-generation calls**. Hadi's 2026-12-13 03:47 rules (real high-quality 3D geometry, tube shafts and cone heads, no 2D fans, no flat planes or shaded areas, local-origin bending by real equations, film style of Unit 5 P10–P12) are met by rendering every panel in Blender 4.2 (Cycles CPU, fog glow, dark void) from seeded data:

- data: `v1work/gen_tree_u10.py` → `v1work/data_u10_v1.json` (rng seed 1010; 13 concept directions; tree with global origin G, 8 phantom origins, exactly 50 leaf directions; one constant ness direction N)
- bend equation: cubic Hermite leaving each phantom origin tangent to the incoming stem (k0 = 0.35, k1 = 0.9), documented in gen_tree_u10.py
- cameras and per-panel state: `v1work/shots_u10_v1.py` → `shots_u10_v1.json` (one panel per locked beat, 25 panels)
- renderer: `v1work/scene_u10_v1.py` (helpers copied from units/unit-05/v4work/scene_u05_v4.py)
- lettering: balloons and name tags placed by code (units/unit-01/lettering.py), never drawn by a generator

If a later version adds generated images (e.g. comic restyle), each prompt is logged here before the call.

## v2 render specs (written before any v2 render, UPDF-MATCH-U10V1 row 11772, 2026-12-13 09:55 EST)

Still **no image-generation calls**. v2 = Blender 4.2 Cycles CPU re-render of all 25 panels from `v2work/`:
- data `v2work/gen_tree_u10_v2.py` → `data_u10_v2.json`: identical to v1 (seed 1010, 50 leaves, same nodes, same concept13) except the 5 non-route inventions siblings (car, wheel, bridge, phone, lamp) now sit on a 3D BALL around the inventions phantom origin (azimuths 72° apart, polar 62–105° from the incoming stem) — fresh check v1 P21 OFF (wedge = fan).
- `v2work/scene_u10_v2.py`: (1) arrows, stems, rings and the plus sign are LIT Principled tubes + cones (base = film colour, roughness 0.28, coat 0.6, emission 0.22×strength) under a camera-relative key/rim/fill sun rig (L-522); origin cores stay pure emission. (2) stems leaving a non-centre origin are cubic Hermite fillets tangent to the incoming stem (k0 0.35, k1 0.9) → no V corners (P6/P7/P11/P16–P18/P23). (3) halo = glowing emissive core sphere r 0.11 + one thin lit ring tube r≈0.42 perpendicular to the incoming stem; the v1 emission volume ball (read as a flat filled disc) is gone (P7/P8/P9/P11/P12). (4) per-arrowhead projections `_heads` for tag placement. (5) 64 samples + denoise (v1: 20).
- `v2work/shots_u10_v2.py` camera changes: P6 rides 1.5 behind/0.25 above the boat tip looking home (lens 24); P7 adds a boat-line mark for its tag; P10 side view with boat, house, both ness tips and the combined ness arrow in frame; P12 pulled back so new/useful/clever and all three ness arrows are in frame; P21 view from above-behind the inventions origin so the 7 directions read as a ball with bends. Other cameras unchanged; B088.5 still draws exactly 50 leaves.
- Overlays `panels_u10_v2.py`: tags placed just past their own target (≤90 px, leader line when moved), never over an arrowhead or origin; balloon content pad 14 px; second balloon must follow the first in reading order (below it, or right of it on the same row).
- Every render goes through `tools/render_slot.sh`, one panel per call.
- v2 amendment (before re-render of P2–P4/P21, 2026-12-13 ~10:35 EST): lit base colour and coat scale with the arrow's strength (kd = min(1, strength/1.2)) so background/dimmed arrows stay faint under the key light, as in v1 (first v2 test of P3 showed the 'faint' arrows lit full bright). P1 unaffected (all its arrows ≥1.2).
- v2 amendment 2 (2026-12-13 ~14:50 EST, before re-rendering P6/P7/P8/P11): a projected-route check (`/tmp/routechk.py` logic: turning angle over ±6 samples of the projected G→ideas→inventions→boat route) found P6 145°, P7 138°, P11 78° — the 3D route turns only 25°/29° but those cameras looked along it, folding it into a V on screen. Cameras moved sideways: P6 eye +1.5 side; P7 eye −1.0 side −0.5 N; P11 eye −1.0 side −0.5 N → projected worst turn 2.5°/2.1°/0.6°. P8 adds a tag mark on the boat line (the boat tip sits at the frame edge).
- v2 amendment 3: P21 eye moved to [3.649, 0.719, 5.475] (az 195°, el 50°, 57° off the stem): largest screen gap between the 7 inventions directions 86° (was ~170°), so they surround the origin as a ball.
- v2 amendment 4 (before P7 re-render): P7 camera pulled back to 2.0 from the inventions origin (eye curve(boat,1.0) − 0.5 N − 1.5 side, projected worst turn 7.3°), halo ring r 0.32 — the 1.1-unit camera made the core/ring fill the frame and left no balloon room.
- v2 amendment 5 (2026-12-13 ~18:45 EST, before round-2 re-renders, from fresh_check_v2 OFF P6/P7/P13/P21): highlighted route stems now one even tube radius 0.03 = the boat arrow (removes the thickness step / funnel). P6 camera low beside the boat tip looking back at the center G (eye tip+1.5 along boat +1.2 side +0.1 N; projected worst turn 12.6°). P7 eye curve(boat,1.15) −2.0 side −0.5 N, 2.34 from the inventions origin (worst turn 1.5°). P13 eye −1.0 N (worst turn 0.7°). P21 eye [12.625, 4.748, −2.622] (az 30°, el −30°): all 7 inventions tips ≥326 px from the origin on screen, largest angular gap 86°, one direction toward and one away from the viewer (ball read).
  (amendment 5 radius change applies only to panels re-rendered after it: P6/P7/P13/P21; P11/P16/P17/P18/P23 keep their fresh-check-CONFIRMED renders.)
