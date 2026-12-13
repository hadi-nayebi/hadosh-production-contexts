# asset-u04-houseboat-home (row 13158, ASSET-U04-HOUSEBOAT-HOME)

Houseboat home-dressing variant from stamped Unit 4 PDF v5 panel P13
(B044 "But the houseboat was designed to be a home. / Where does that purpose
show up?"; Hadi stamped visuals v4 2026-12-13 02:46, art unchanged in v5).

- `houseboat_home00.png` … `houseboat_home18.png` — 19 turntable frames,
  420x280 RGBA, transparent background, same camera-drop progression and
  lighting as `assets/cut-parity/b036-040/houseboatNN.png` and the cutter
  asset (row 13148).
- Look: teal ceramic barge hull with 3 warm lit (amber emissive) portholes,
  cream cabin with 2 warm lit portholes and teal roof, chimney with curling
  smoke puffs, potted plant on the roof, washing line with 3 cloths on deck
  beside the cabin.
- `houseboat_home.py` — Blender procedural source (Cycles; env HB_FRAMES /
  HB_OUT select frames and output dir). No image-generator call; spec recorded
  in plans/context/units/unit-04/PROMPTS.md before rendering.

Asset only: placement, timing and motion stay in JSON (APPLY row 11161,
UPDF-APPLY-U04). Frame index = same turntable step as houseboatNN/cutterNN,
so JSON can swap frame-for-frame.
