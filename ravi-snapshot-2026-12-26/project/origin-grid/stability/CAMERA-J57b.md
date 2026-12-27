# J57b: Unit 5 look-back camera path (Dec 24, 2026, 15:25 EST)

Files: `camera_lookback.py` (path + `apply_to_camera(cam)` for J57), `camera-lookback.json` (265 keys, f2972–3236),
`check_camera.py` (pure Python checker; `--existing` reports every Unit 5 grid event, `--all` prints per frame),
`u5-camera-existing.json` (camera matrices f1–3236 read from Direction-05-AB-base149.blend, 3,236 f).

## Why the old move fails
For a world-fixed grid, the on-screen line angles depend only on how the camera is turned. The old look-back turned the camera
89.4° (f2984–3112) while C3 was on, so C3's lines swept about 84–90° and went edge-on (8.3°). Path smoothing can't fix that.
The only fix is to stop turning the camera while the distant grid is in view.

## New path (beats and 3,236 frames unchanged; follows Hadi's 15:18 rule)
- f2972–2984: hold the wide pose.
- f2984–3075: slide to the hub with orientation held exactly. This reuses the proven two-way slide positions (old f1615–1716, retimed 101→91 f).
  The distant grid's lines leave the frame at f3022. The camera moves toward the world-fixed hub, and the grid passes out of view
  through parallax; it is not hidden.
- f3075–3123: the turn starts slowly, 8° of 112.7°, while C3 finishes its dissolve.
- f3123–3236: the turn completes. The camera position orbits the world-fixed hub O, and orientation passes through a look-at-O key, so the hub stays in frame
  (x 483–1164, y 348–510). The turn eases to zero at f3236, exactly on the existing landed pose (position diff 0, orientation diff 0),
  which is Unit 6's start pose.

## Numbers (check_camera.py, OVERALL PASS)
C3 distant grid while visible, f2972–3123:
- AX0 rotation total 5.73°, max 0.33°/frame; visible lines span 4.96°.
- AX1 rotation total 4.57°, max 0.24°/frame; visible lines span 4.29°.
- Minimum edge-on 17.8° (at f3123).
Limits: ≤10°, ≤0.5°/frame, ≥15°. All three PASS.

Existing camera, other Unit 5 grid events:
- A1 local f303–537: 0° rotation (static camera). Edge-on reaches 8.0° (no distant limit applies; flag for J57: the grid is near edge-on).
- A2 local f694–880: 0° rotation, edge-on 8.0° (same flag).
- **C1 distant f1250–1869: FAIL.** The camera turns 88° at f1399–1457 while C1 is on; lines rotate about 90°, max 3.4°/frame, edge-on 8.2°.
  The fix has the same shape as here: C1 must not be on during the 1399–1457 turn (appear after f1457, when the side pose is reached), or that turn needs a redesign.
  This is outside the look-back; it needs Ravi's decision.
- B local f1744–2019: 0.3° rotation, edge-on ≥71.9°. PASS.
- C2 distant f1989–2353: 0° rotation (pure slide), visible lines span 4.9°, edge-on ≥17.6°. PASS.
- LM local f3075–3236 on the new path: rotates about 90° with the landing turn ("as the shafts line up"). It is a local grid seen while
  the camera turns to it, so the distant limits don't apply. Max step 1.3°/frame; edge-on ends at 9.5°, which is the Unit 6 start pose.

## Camera-pinned objects in the Unit 5 base (Hadi 15:18 rule; the camera path was not bent to hide any of them)
Read from source in unit5-ravi-v2/project (stage.py `screen()` = camera position + screen offset × depth):
1. `light()` in direction.py and the `Distant | hearth` spheres in memory.py: the distant-origin glow and the bend-joint lights sit at `screen(x,y,.81)`,
   0.81 u in front of the lens, with screen-constant size. They are not world objects.
2. The bend corner `fork = joint(t)`: grid event B used `fork(camera)` via `fork_from_hearth`, which inherits #1.
3. Arrow sizing in vectors/memory: shaft radius, head and pin sizes use `pix = depth/F`, so they are screen-constant, not world-constant.
   Heads are screen-aligned: `offset = p - screen(project(root) or (640,360), depth)`, and `local = screen(...)` for phase < .56.
   The ray bends toward the screen, and `gauge` scales from the on-screen gap. This conflicts with the kit's world-constant arrow standard.
   I have not verified whether the kit conversion already replaced it in the v7 base.
4. `face()/label()/card()/photo()/inkline()`: every label, card, photo print and ink line is a screen overlay keyed to the camera each frame.
5. Already in FIX-SPEC: the LM/#14 grid frame (screen-pinned Unit 6 frame) and the dashed landed-axis thickness from the px ratio.
These read correctly from the baked camera only. Any new camera path changes how they look, so they need world placement before the look-back render.
Not done here (outside J57b; owner decision needed).

**Consequence for J57 (important):** stage.py bakes each of these objects' world position per frame from the OLD camera.
If only the camera keys change in the .blend, the hearth glow, joints, labels, cards and screen-sized arrows stay where the old camera
put them, and they will visibly float or drift under the new path in f2984–3236. Either rebuild those objects at world points
with world sizes (Hadi's 15:18 rule, the right fix), or regenerate them from the project with the new camera. Never key the new camera
over the old bake alone.
