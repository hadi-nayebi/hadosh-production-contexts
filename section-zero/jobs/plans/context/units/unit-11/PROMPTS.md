# Unit 11 — image prompts / render specs log

## v1 (UPDF-MATCH-U11V1, row 11832) — 2026-12-13 04:50 EST
No generative image calls. Every panel is a real 3D render in Blender 4.2 (Cycles CPU) from seeded data
(`v1work/gen_data_u11.py` → `data_u11_v1.json`, base = Unit 10 v1 token-space tree so Unit 11 opens on exactly the view Unit 10 ends on).
Geometry: emissive tube shafts + cone heads (helpers copied from units/unit-10/v1work/scene_u10_v1.py ← unit-05 v4), dark void,
fog glow, local-origin bending by cubic Hermite curves (k0/k1 from the Unit 10 data). No 2D fans, no flat planes/shaded areas.
Layout (Hadi 03:59): map on the left of frame, words with their own arrows on the right, summed head to tail into one gold total;
matching families light up on the map. Context window = wireframe box made of tubes (no plane).
Per-panel shot specs: `v1work/shots_u11_v1.json` (written before rendering). Tags/balloons are code-placed (overlay + unit-01 lettering).
