# Unit 10 storyboard — image prompts / render specs

Written before any render or image call (Ravi, UPDF-MATCH-U10V1 row 11772, 2026-12-13 04:40 EST).

v1 uses **no image-generation calls**. Hadi's 2026-12-13 03:47 rules (real high-quality 3D geometry, tube shafts and cone heads, no 2D fans, no flat planes or shaded areas, local-origin bending by real equations, film style of Unit 5 P10–P12) are met by rendering every panel in Blender 4.2 (Cycles CPU, fog glow, dark void) from seeded data:

- data: `v1work/gen_tree_u10.py` → `v1work/data_u10_v1.json` (rng seed 1010; 13 concept directions; tree with global origin G, 8 phantom origins, exactly 50 leaf directions; one constant ness direction N)
- bend equation: cubic Hermite leaving each phantom origin tangent to the incoming stem (k0 = 0.35, k1 = 0.9), documented in gen_tree_u10.py
- cameras and per-panel state: `v1work/shots_u10_v1.py` → `shots_u10_v1.json` (one panel per locked beat, 25 panels)
- renderer: `v1work/scene_u10_v1.py` (helpers copied from units/unit-05/v4work/scene_u05_v4.py)
- lettering: balloons and name tags placed by code (units/unit-01/lettering.py), never drawn by a generator

If a later version adds generated images (e.g. comic restyle), each prompt is logged here before the call.
