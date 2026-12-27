# J65 (Dec 24, 2026 ~15:26-15:30 EST): Unit 6 world-space edits, code only

build.py is NOT in the v5 chain (v5 <- v4b <- ... <- v1 RETIMED + scripts/c*.py), so editing it changes nothing
in the scene. Both edits are scene patches that run inside rebake_u6_17.py BEFORE the grid bake, with asserts.
Backups of the pre-edit files: /tmp/u6_grid_frames.pre-j65.py, /tmp/rebake_u6_17.pre-j65.py (ephemeral).

Edit 1 home pins: gf.fix_home_pins(sc, ctr). Pin positions were already world-constant once the house vector lands
(endq and 4.6/F are constants; plane normal = house axis -> 0.000 deg old vs new). Lens-derived part was SIZE
(radius = r_px*depth/F each frame) and the core offset along the camera back vector. Now radius = authored px growth
at the fixed end depth (world size), core along the house axis. End-frame look identical (asserted ratio 1).
frame17 unchanged in method; new assert: fitted normal vs house shaft axis <= 0.5 deg (logged normal_vs_house_axis_deg).
NOT fixed (flag): build.py copy_and_homes grows the whole house vector with a dolly-compensated scale during
travel (t 57.7-60.94): camera-derived size by design. Needs its own job/decision.

Edit 2 dashed axes: gf.relay_axes(sc, O14, AX14, L14). 'Axis j i' -> world rods through O along axes[j], 20 dashes,
span +-1.5 L, 55% duty, centre (i+.5)*step = g3_build_u5v7 landed pattern. Radius = AX_RADIUS_L*L = 0.0030*L fixed world.
Transform F-curves removed; colour/alpha keys kept. Asserts per rod at f1/300/555/640/672: centre <=1e-6, axis <=0.01 deg.
Flag for J64: g3 landed rods use template scale x thick (not this constant). For one world transform at the 5->6
join, g3 must use radius gf.AX_RADIUS_L * L and the same j->axis mapping (Unit 5 colours per axis vs Unit 6 one colour).
Key-signature gate now taken after the axis relay; new check 'axes_world_rods'.
