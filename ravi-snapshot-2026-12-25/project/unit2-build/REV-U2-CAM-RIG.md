# REV-U2-CAM-RIG — right way (2026-12-25 06:14–06:20 EST)

Reviewed: curved Bezier camera/aim rails (9+9 points, resolution 64) + 16-key dolly
property + 18-key aim remap driver + Damped Track in unit2-build/spec/camera.json,
kit/spec_eval.py mirror (rail_point/damped_track/camera_rig_matrix), kit/rigs.py
camera_dolly_rig curved variant, fit_cam_rig.py authoring via extract_spec.

Independent probe (scratch/rev-u2-cam-rig/probe.py, flock cpu.lock nice 15; not
fit_cam_rig.proof): Euclidean worst 0.0086 px at f58 over 1,220 object origins,
every frame 1-2748 vs FIX1 evaluated dump (builder Chebyshev claim 0.0076 px);
dense grid on z=0.08/z=1.2 planes worst 0.0099 px at f58; camera position error
max 5.1e-5 u, rotation error max 2.7e-4 rad; static hold f60-2748 worst 1.5e-5 px.
Tol 0.05 px. Builder check rerun: CAM RIG PASS worst 0.0076 px at f58.
Round-trip proof file PASS (composition max 3.51e-6, camera f43).

Known-bads, isolated (frames 1-59, Euclidean): straight rails + Damped 18.00 px
(builder straight case also flips to Track To; isolated form still fails),
straight + Track To 18.00, no aim remap 13.03, Track To on curved rails
non-finite at f59 (pole), end +0.02 3.16, target +0.02 6.13, dolly keys +1 frame
16.59, rail mid point +0.02 2.90. All >> tol.

Ranges: dolly and aim remap fine-sampled min 0 max 1, monotonic non-decreasing,
remap(0)=0 remap(1)=1, remap key x strictly increasing — no overshoot past the
rail ends for Follow Path to clamp/wrap. Rail first/last co == start/end and
look/target exactly; endpoints authoritative in both mirror and builder.
Unit 1 rig declares no rails/constraint, so it takes the unchanged straight-lerp
+ Track To branch (up UP_Y = track_to default).

Method: one kit rig (camera_dolly_rig) film-wide; curved rails only where the
authored move is curved (0.119 u off line), Damped Track where Track To has a
roll pole at straight-down — per-shot objectively correct, sparse keys, no
per-frame baking. Blender 4.3 manual: Follow Path fixed position, Damped Track
minimal rotation, driver F-curve remap. Right way.

Flag, no redo: GEN build verify (kit/build_unit.py) asserts built camera
POSITION vs mirror <1e-4 every frame, not rotation — an aim-rail/remap/Damped
Track rotation mismatch in Blender would not fail there. It is caught downstream
by U2-COMPARE/gate vs the dump before render, and the job claim_proof boundary
states the pos-only assert accurately; adding a rotation assert to verify is a
cheap hardening for the GEN build job.
