# A09 + C4-photos: photo prints get a real world spot (Dec 24, 2026, code only)

Files (origin-grid/stability/atomic/):
- print_world_core.py: pure numpy core (frozen-camera build, scale about the eye, checks)
- c4p_u34_print_world.py: Units 3 and 4 (B033 / B040 print root, parented to the camera at depth 4)
- a09_u5_prints_world.py: Unit 5 (Memory 01 / Memory 02 prints, film rails, ink underlines)
- test_mock_prints.py (+ .log): 17/17 PASS, synthetic moving camera

Method: M_new(f) = Cam(f_ref) @ inv(Cam(f)) @ M_old(f). Cam(f_ref) is one constant (main key = middle of the
longest camera-still run with the print at full size/opacity), so there is no per-frame camera term. Pixel-identical
at f_ref and wherever the camera equals the f_ref pose; real parallax when the camera moves.
- U3/U4: unparent the root; push it back along its own pixel rays (7x7 ray grid, scene.ray_cast, skipping the print and
  camera-borne objects) to 1% in front of the nearest surface behind it (map/bench), scaled about the eye: same pixels.
  Never moved closer than authored. Only the on/off scale keys remain, x the same factor.
- U5: per-frame rekey of location/rotation; underlines moved from depth 1.10 onto the print face (0.995 x print depth).

Measured from code + u5-camera-existing.json (v7 3,236 timing, default clock for prints):
- Memory 01 visible v7 f9-422. Camera moves f9-41 (0.375 u dolly at depth 43, print 2-61% grown: invisible change) and
  f337-422 (camera turns ~10 deg at f360 alpha .63, ~28 deg at f380 alpha .10, print gone ~f395): the print now drifts
  off with the turn while it fades. Print accents f139-234: camera still, no change.
- Memory 02 visible v7 f784-1000. Camera still to f911, then turns 2.5 deg (f930), 9.7 (f950), 18.5 (f970) while the
  print is at full opacity (.98), fading only from ~f975. The world print will slide roughly 400 px across the frame
  before it fades. Print examples (underlines) f890-988 ride with it (pushed onto the print face).
- ROOT CAUSE FLAG: in the base timing the camera's oblique turn starts at 23.62 s, AFTER Memory 02 fades (23.50 s).
  In v7 the camera runs on the 'Camera' prefix clock, 16-49 old frames ahead of the prints' default clock, so the turn
  now overlaps the full print. This is a retime artefact, not authoring. Fix belongs to the timemap (put Memory/Print
  objects on the Camera clock for f784-1000 and f337-422, or vice versa), decided before A09 runs; then rerun A09 and
  the changed window shrinks to whatever genuine overlap remains.
- U3/U4: camera motion during the print window can't be read without Blender (scenes are compressed). The B033 plate
  cache is one camera frame (cam1385), which suggests a still camera; the script measures it and writes the changed
  frames to reports/C4P-U3.json / C4P-U4.json. If no frame changes, no render is needed.

Order/compatibility:
- U3 C1 moves the boats on the map, so the B033 photo no longer shows the map behind it: re-run exposure.py (image swap
  only, it does not touch the transform) after C1, before or after C4P. Same for U4 B040 after C1b, and the Unit 5 B040
  copy (J44 swap in g3) must take the re-exposed U4 image.
- verify_print.py's tile check still holds on frames where the camera equals the f_ref pose.
