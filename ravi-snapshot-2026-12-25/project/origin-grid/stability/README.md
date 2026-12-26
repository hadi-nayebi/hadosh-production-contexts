# origin-grid/stability

## motion_audit.py: motion checks from Blender data, no render (J60, Dec 24 2026)

Hadi (15:17): check the motion from Blender's data, not only frame by frame. This tool reads the saved scene's
baked keys and its camera on every frame, projects through the real camera and asserts FIX-SPEC.md plus the
world-space rule (Hadi 15:18/15:21). It never renders and never looks at pixels. Brightness, fades, overlaps and
phone legibility still need frames, so the review checks frames after this tool passes.

```
# inside Blender (opens a .blend). Run it under the render-slot flock like any Blender run.
~/workspace/tools/blender-4.3.2/blender -b SCENE.blend -t 2 --python motion_audit.py -- \
    --frames 1-3236 --preset u5 --out audit.json [--dump dump.json] [--world-step 3] [--eval fcurve|frameset]
# pure Python, on a dump
python3 motion_audit.py --from-dump dump.json --frames 2972-3236 --preset u5 --out audit.json
# unit join (Unit 5 end vs Unit 6 start): dump both, then
python3 motion_audit.py --from-dump u5.json --join-with u6.json --preset u5 --frames 3075-3236
```
Options: `--ref NAME=x,y,z` adds reference origins. `--free A-B` exempts local events that start in A–B from G3:
they are deliberately not at a reference point, but every other check still applies. `--preset u5` sets ref O from
camera_lookback.py and free 1744–2019 (event B, frozen point). `--preset u6` sets O and free 2220–2346 (#17 house fit).
`--distant-prefix` defaults to 'Common grid'. The exit code is 0 for PASS and 1 for FAIL. FLAG lines never fail a run.

Grid read-back: for each kit prefix ('Origin grid', 'Common grid'), `line Px` gives the location (origin), local
X and local Z. `line Py` gives local Y. `line x+1` and `line y+1` give L exactly from the line pitch. Scale 1e-9
means off. An event is a run of consecutive on-frames. A grid that moves or is replaced inside a run shows up in G1/G6.
Evaluation uses fcurves directly, which is fast. It falls back to frame_set when constraints, drivers, NLA strips,
non-object parents or delta transforms are present.

What each check prints (one line per event: `PASS|FAIL <code> <event> ...`):
| code | prints | limit |
|---|---|---|
| G1 | origin drift u, axes drift deg, L drift | ≤1e-6 u, ≤0.01°, ≤1e-6 |
| G2 | worst pairwise axis angle off 90° | ≤0.1° |
| G3 | local centre to ref point, max u and px over every frame (`INFO ... free` when exempt) | ≤1e-4 u, ≤1 px |
| G4 | distant: per axis, total/range of on-screen rotation, max step and its frame, visible-line span; min edge-on and its frame | ≤10°, ≤0.5°/f, ≥15° |
| G5 | frames with ≥2 grids on, worst matching-axis mismatch, frame and pair | ≤0.5° |
| G6 | max grid-caused step per frame (both origins projected with the same camera, so camera parallax cancels), px and deg, frame | ≤2 px, ≤0.5° |
| G7 | join: landed grid vs next unit's first grid, origin u, axes deg | ≤1e-4 u, ≤0.1° |
| W1 | object riding with the camera: moving steps pinned / total, frame span | FAIL (text too) |
| W2 | non-text object turning with the camera (billboard); text gets the verdict OK-text | FAIL |
| W3 | `FLAG` scale proportional to camera distance, and the % change in distance | flag: OK only as line width |
| W4 | parented to the camera / constraint targeting the camera | FAIL |
Also `INFO` lines: the edge-on minimum for local grids (no limit), the eval mode, and read progress every 200 frames.

Tests: `python3 tests/test_motion_audit.py` (log `tests/test_motion_audit.log`). These use real Unit 5 camera matrices
(u5-camera-existing.json, J57b path) with synthetic grids and objects.
- World grids on the J57b path pass, and the numbers match check_camera.py exactly (C3 AX0 5.73° / 0.330, AX1 4.57° / 0.242, edge-on 17.8°).
- The existing camera fails G4 (AX0 89.8° on-screen).
- The 0.156 u-off LM fails G3 (893 px).
- The 35° tilted common grid fails G5 (35°) and G4.
- The 41° skew fails G2.
- A camera-pinned grid fails G1 and G6.
- A no-gap replacement fails G6 at f3150 (100.7 px).
- An arrow pinned before the lens fails W1. A non-text billboard fails W2. A text card facing the camera is OK-text.
  A screen-sized dot is flagged W3. A static object is silent.

Not yet proven: the Blender-side reader (`blender_dump`) has only been compile-checked. Its first real run happens in the
slot, on the J58 proof scene. Run it with `--dump` and compare G4 for C3 with check_camera.py before trusting it.
