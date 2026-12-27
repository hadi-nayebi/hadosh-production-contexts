# U6-GEN-C1 crude end-to-end proof — fault list (2026-12-26 15:48–15:54 EST)

CRUDE run only: spec/props/camera reviews were open at launch; NO draft to Hadi,
no delivery, no film_gate record. Two Blender sessions under render-slot/blender.lock
(lock wait 0 min both; build 2.1 min, rebuild 1.9 min). No blend saved, no GEN dump,
so no compare run and no picture checks were possible. compare_u6.py is written and
selftested (NaN fail-closed, retime insert-hold) ready for the next session.
Logs: build-c1.log, build-c1-2.log, u6-gen-c1.blend.selftest.json (this folder).

## Faults, all at once

1. FIXED in run: kit/spec_eval.py assumed layout rot_euler; Unit 6 layout is
   rot_mode QUATERNION + rot_quaternion (136/136 objects), anim carries 32
   rotation_quaternion channels. VERIFY composition crashed KeyError rot_euler
   (build-c1.log). Patch: quat_mat() (refuses zero/NaN/wrong-length by name) +
   object_basis/basis_with_delta quaternion route; probed plain-Python:
   world_matrices U6 f100 = 136 objects finite, 3 bad quats refused.
   Rebuild VERIFY composition bad 0 missing 0.
2. BLOCKER (kit): grid-only multi-hub plan cannot save. sets.json declares hubs+
   grids, no arrows.json (fleet tip arrows pending owner U5-ARROW-3D, still
   running), so plan arrows=[] and kit/arrow_layer.verify_looks returns
   'arrows: no built objects (empty evidence)' unconditionally when made is
   empty; verify_layer asserts, build dies after all layers OK, nothing saved
   (build-c1-2.log). Fix shape: empty-evidence only when plan declares arrows;
   grid/hub verify already runs separately. NOT patched here: arrow_layer.py is
   U5-ARROW-3D's live file and Unit 4 C1 has slot priority; no further U6
   Blender session until U4 C1 build is through (coordinator 15:52).
   Also verify_layer judges at sc.frame_end (2323), outside chunk 1-702.
3. MF10 facing (mine per coordinator 15:54): builder has NO facing route —
   grep kit/build_unit.py/asset_place.py: no DAMPED_TRACK/facing consumption;
   only kit/rigs.py camera constraint. Spec: 42 FONT, 0 FONT rotation channels,
   0 constraints in layout, library 0 constraints. BUT blanket facing all 42 is
   wrong, measured on v5g dump C1 drawn frames: 31 drum-engraved FONT rotate
   with the drums (rotation change vs first drawn frame 0.43–0.94 for the 6
   drawn in C1; extract_spec_u6.py:166 dropped ALL FONT rotation as 'baked
   facing'), while 11 label FONT (ID/Role/Follow cutter+houseboat, Use 0-3,
   Voyage) rotation change 0.0000 in C1 (camera static, dolly 0 to f758).
   Needed: (a) spec-fill restores engraved FONT rotation channels (or drum
   parenting) — compare will FAIL them by name until then, no exemption;
   (b) kit facing declaration (anim.json facing list -> Damped Track TRACK_Z
   to shot camera on the override, rotation only) for the 11 label FONT,
   proven in the next Blender session before it is trusted. Not implemented
   untested into shared kit while U4 builds on it.
4. Picture gaps declared, not faked: fleet tip arrows absent (U5-ARROW-3D
   running; spec-pending/u6-arrows-pending.json shaft_d TODOs owned by it) —
   compare_u6 FAILs drawn-in-ref-not-in-gen by name for them; camera is the
   static reference rig (MF9 off-axis move owner U6-CAM-RIG, still running;
   VERIFY camera pos err 1.02e-06, rot err 1.82e-06 rad vs reference).
   Leaders absent by declaration (MF4 removed entries in
   intended-differences.json, judged must-not-draw); house absent in C1 (MF3);
   grid built at Hub | local (L6c ok, z_axis True) — hub/grid picture judgement
   waits for a saved blend + dump.
5. Builder selftest (information only, does not block): 24/26 PASS; FAIL
   'camera rig vs spec rail/channels' IndexError, and 'owner resolution'
   (placement: camera_object not shot camera; census rot malformed [0,0,0]
   for quaternion objects — same quaternion-blindness as fault 1, in
   check_expect/blend_census). CI film checks not PASS: builder-preflight,
   u2-cam-rig, arrow-logic (known owners), qa-join-music NOT RUN.
6. Layers that built OK in-session: L0 render 1-2323, L1 no set (MF16),
   L2 assets 15 groups/136 objects, L2c hubs ok arrows 0 leaders 0,
   L4 anim 541 channels, L4b hide 136 carriers (VERIFY hide_render bad 0),
   L5 look 0 params, L6 camera rig ok, L6c grid ok, L7 sound 0 strips
   (sound.json not consumed into strips in this build — check next session
   whether chunk build should carry audio strips).
7. Dry-run known gap stands: L6c_grid FakeMatrix.Identity stand-in error
   (unit6-build/assets/dryrun-1-702.log); real Blender L6c passed.

## Next session (after U4 C1 through)
Fix fault 2 (verify_looks grid-only) + fault 3b facing route + spec fault 3a,
rebuild 1-702, dump-gen 1-702 (--look spec:unit6-build/spec/look.json),
compare_u6.py vs unit6-build/dump/v5g (retime-mapped), picture checks
(leaders/house absent, grid at hub, screen floors if heads/lines exist),
then draft only after reviews close.
