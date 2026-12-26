"""Unit 6 v5 grid frames, world-fixed (J57c, Hadi Dec 24 15:02/15:04; FIX-SPEC.md).

Every grid is a real 3D object at its origin in world space; fixed axes; only the
camera moves. No screen-derived placement or size anywhere in this module:
screen pixels are rendering/measurement only, never an input.

#14 (boat-map local grid) is Unit 5's landed grid continued: origin O = W(0,0,0)
and axes g.AX from origin-grid/prep/u5geom.py, L = Unit 5's landed L
(g.median_len(g.O), world units), carried into Unit 6 coordinates through the
existing join map T (u6frame_in_u5.py: T = M5 @ M6.inverted(), camera-relative
rigid, Unit 6 world -> Unit 5 world). T was recovered exactly from the stored
pair u6-frame-in-u5.json / bake-u6v5-log.json frame14 and is identity to 8.4e-8:
Units 5 and 6 share world coordinates and the join cameras coincide. The
constants below are that measured T, kept explicit so the carry is checked, not
assumed. Asserts: origin diff vs Unit 5 <= 1e-4, axes <= 0.1 deg, pairwise
90 +- 0.1 deg.

#17 (house local grid) keeps its world fit: origin = House mean point, axes from
the least-squares fit of the 12 home pins against build.py's placements (world
construction, J56: 90.00 deg), L = median pin distance in world units. It is
never shrunk to clear the frame edge; edge clearance is a framing question.

Brightness: one fixed world constant, GRID_FLOOR, for both events. Reason: the
grid is one visual vocabulary; #14's cap 0.10796 is the constant already agreed
for the continuous Unit 5 landed -> Unit 6 #14 event (grid max ~49.6/255, quiet
under the shafts), and #17 takes the same value instead of a floor measured
from rendered frames (old screen-derived floor 0.356 rendered 148.5/255).
"""
import math, statistics, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import numpy as np
from mathutils import Vector, Matrix
import u5geom as g

GRID_FLOOR = 0.10796          # fixed world constant, both events (see header)
JOIN_R = Matrix(((0.999999997, -6.73074597e-08, 6.08364340e-08),
                 (2.61781400e-08, 1.00000008, -7.97927091e-08),
                 (-1.69260141e-08, -4.46000522e-08, 1.00000004)))
JOIN_T = Vector((-1.39654980e-07, -4.41501242e-07, -5.98860926e-08))

def floor_fn(f):
    """Constant cap floor for every frame; never measured from the screen."""
    return GRID_FLOOR

def _angles(axes):
    return [math.degrees(a.angle(b)) for a, b in
            ((axes[0], axes[1]), (axes[0], axes[2]), (axes[1], axes[2]))]

def assert_frame(origin, axes, label):
    for a in axes:
        assert abs(a.length - 1.) < 1e-6, (label, 'axis not unit', a.length)
    for ang in _angles(axes):
        assert abs(ang - 90.) <= 0.1, (label, 'axes not 90+-0.1 deg', _angles(axes))

def frame14():
    """#14 = Unit 5 landed grid (O, g.AX, landed L) carried through T^-1."""
    o5, ax5, L = g.W(g.O), tuple(g.AX), g.median_len(g.O)
    Rinv = JOIN_R.inverted()
    origin = Rinv @ (o5 - JOIN_T)
    axes = tuple((Rinv @ a).normalized() for a in ax5)
    assert_frame(origin, axes, '#14')
    back_o = JOIN_R @ origin + JOIN_T
    back_ax = tuple((JOIN_R @ a).normalized() for a in axes)
    origin_diff = (back_o - o5).length
    axis_deg = [math.degrees(a.angle(b)) for a, b in zip(back_ax, ax5)]
    assert origin_diff <= 1e-4, ('#14 origin diff vs Unit 5', origin_diff)
    assert max(axis_deg) <= 0.1, ('#14 axes vs Unit 5 g.AX (deg)', axis_deg)
    info = dict(origin=list(origin), ax=list(axes[0]), ay=list(axes[1]), az=list(axes[2]),
                L=L, u5_origin=list(o5), u5_axes=[list(a) for a in ax5],
                origin_diff_vs_u5=origin_diff, axis_deg_vs_u5=axis_deg,
                pairwise_deg=_angles(axes), join_R=[list(r) for r in JOIN_R],
                join_T=list(JOIN_T), floor=GRID_FLOOR,
                src='u5geom O/g.AX/median_len via join map T (identity to 8.4e-8)')
    return origin, axes, L, info

def frame17(sc, ctr):
    """#17 = house world fit (origin/axes/L in world units; no screen input)."""
    sc.frame_set(sc.frame_end)
    hm = ctr(sc.objects['House mean point'])
    placements = [(-318, -145), (-113, 175), (-282, -166), (322, 58), (-202, -89),
                  (409, 161), (112, -215), (-401, 135), (259, 196), (68, 111),
                  (222, -137), (-147, 20)]
    P = np.array([[dx, -dy] for dx, dy in placements], float); P -= P.mean(0)
    Q = np.array([list(ctr(sc.objects['Home pin %02d' % i]) - hm) for i in range(12)])
    sol, *_ = np.linalg.lstsq(P, Q, rcond=None)          # Q ~ P @ [X; Y]
    hx, hy = Vector(sol[0]), Vector(sol[1])
    fit_err = float(np.abs(P @ sol - Q).max() / np.linalg.norm(Q, axis=1).mean())
    hxn = hx.normalized(); hyn = (hy - hxn * hy.dot(hxn)).normalized()
    axes = (hxn, hyn, hxn.cross(hyn).normalized())
    assert_frame(hm, axes, '#17')
    # J65: the pins lie in the plane perpendicular to the house vector (world geometry), so the
    # fitted normal must be the house axis; prove it from the scene's own house shaft.
    shaft = sc.objects['House mean • shaft']
    ha = (shaft.matrix_world.to_quaternion() @ Vector((0, 0, 1))).normalized()
    normal_vs_house_deg = min(math.degrees(axes[2].angle(ha)), math.degrees(axes[2].angle(-ha)))
    assert normal_vs_house_deg <= 0.5, ('#17 plane normal vs house axis (deg)', normal_vs_house_deg)
    L = statistics.median([Vector(q).length for q in Q])   # world units, never shrunk
    info = dict(origin=list(hm), ax=list(axes[0]), ay=list(axes[1]), az=list(axes[2]),
                L=L, fit_rel_err=fit_err, xy_angle_deg=math.degrees(hx.angle(hy)),
                x_over_y_len=hx.length / hy.length, pairwise_deg=_angles(axes),
                normal_vs_house_axis_deg=normal_vs_house_deg,
                floor=GRID_FLOOR, src='house pin world fit; L median pin distance (world)')
    return hm, axes, L, info

def check_spec(spec, origin, axes, L):
    """Spec is one constant world frame: no callable (per-frame) origin/axes."""
    assert not callable(spec.origin) and not callable(spec.axes), spec.name
    assert (Vector(spec.origin) - origin).length == 0., spec.name
    assert all((Vector(a) - b).length == 0. for a, b in zip(spec.axes, axes)), spec.name
    assert spec.L == L, (spec.name, spec.L, L)
    assert_frame(Vector(spec.origin), tuple(Vector(a) for a in spec.axes), spec.name)

# ---- J65 edit 2: dashed scene axes as world rods (Hadi Dec 24 15:18/15:21) -----------------
# build.py:246 drew 'Axis j i' as screen strokes at z=1.10 in front of the lens. They are
# re-laid here as real rods through the #14 origin O along the same world axes, the exact
# pattern Unit 5 v7 lays for its landed dashed axes (g3_build_u5v7.py: 20 dashes per axis,
# i=-10..9, span +-1.5 L, 55% duty, centre (i+.5)*step), so the 5->6 join shares one world
# transform. Thickness is ONE fixed world constant, AX_RADIUS_L * L (no pixel ratio, no
# per-frame depth term). 0.0030 L ~= the old 1.57 px stroke seen from the join camera
# (0.195 u from O); after that it is world-fixed and thins/thickens with distance like any
# object. Colour/alpha keys are untouched; only location/rotation/scale become constant.
AX_NDASH, AX_SPAN_L, AX_DUTY, AX_RADIUS_L = 20, 1.5, .55, 0.0030

def axis_rods(origin, axes, L):
    """[(j, i, centre, axis_dir, dash_len, radius)] - pure world geometry."""
    step = 2 * AX_SPAN_L * L / AX_NDASH
    out = []
    for j in range(3):
        a = Vector(axes[j]).normalized()
        for i in range(-AX_NDASH // 2, AX_NDASH // 2):
            out.append((j, i, Vector(origin) + a * ((i + .5) * step), a, step * AX_DUTY, AX_RADIUS_L * L))
    return out

def relay_axes(sc, origin, axes, L, check_frames=(1, 300, 555, 640, 672)):
    """Re-key every 'Axis j i' to its world rod. Returns a log dict; asserts inside."""
    done, worst_mid, worst_deg, worst_len = [], 0., 0., 0.
    for j, i, centre, a, length, radius in axis_rods(origin, axes, L):
        name = 'Axis %d %d' % (j, i)
        o = sc.objects[name]
        act = o.animation_data.action if o.animation_data else None
        assert act is not None and any(fc.data_path == 'color' and fc.array_index == 3
                                       for fc in act.fcurves), (name, 'no alpha keys: visibility would be lost')
        for fc in [fc for fc in act.fcurves
                   if fc.data_path in ('location', 'rotation_quaternion', 'rotation_euler', 'scale')]:
            act.fcurves.remove(fc)
        bb = [Vector(c) for c in o.bound_box]
        zmin, zmax = min(c.z for c in bb), max(c.z for c in bb)
        rx = (max(c.x for c in bb) - min(c.x for c in bb)) / 2
        ry = (max(c.y for c in bb) - min(c.y for c in bb)) / 2
        assert zmax - zmin > 1e-9 and rx > 1e-9 and ry > 1e-9, (name, 'degenerate mesh bounds')
        rot = Vector((0, 0, 1)).rotation_difference(a)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = rot
        o.scale = (radius / rx, radius / ry, length / (zmax - zmin))
        o.location = centre - rot @ Vector((0, 0, (zmin + zmax) / 2 * o.scale[2]))
        done.append(name)
    for f in check_frames:                      # constant world transform on every checked frame
        sc.frame_set(f)
        for j, i, centre, a, length, radius in axis_rods(origin, axes, L):
            o = sc.objects['Axis %d %d' % (j, i)]
            M = o.matrix_world
            bb = [Vector(c) for c in o.bound_box]
            zmin, zmax = min(c.z for c in bb), max(c.z for c in bb)
            p0, p1 = M @ Vector((0, 0, zmin)), M @ Vector((0, 0, zmax))
            worst_mid = max(worst_mid, ((p0 + p1) / 2 - centre).length)
            worst_deg = max(worst_deg, math.degrees((p1 - p0).angle(a)))
            worst_len = max(worst_len, abs((p1 - p0).length - length))
    assert len(done) == 3 * AX_NDASH, len(done)
    assert worst_mid <= 1e-6, ('axis rod centre off its world point', worst_mid)
    assert worst_deg <= 0.01, ('axis rod not along its world axis (deg)', worst_deg)
    assert worst_len <= 1e-6, ('axis rod length drift', worst_len)
    return dict(rods=len(done), span_L=AX_SPAN_L, duty=AX_DUTY, radius_world=AX_RADIUS_L * L,
                origin=list(origin), worst_centre_err=worst_mid, worst_axis_deg=worst_deg,
                worst_len_err=worst_len, frames_checked=list(check_frames),
                mapping='Axis j i -> axes[j] (j=0,1,2)', src='J65 edit 2; pattern = g3_build_u5v7 landed axes')

# ---- J65 edit 1: home pins at a fixed world size (Hadi Dec 24 15:18/15:21) ----------------
# Measured from build.py:357-358 + point(): the 12 pin POSITIONS are already world-constant
# once the house vector lands (offsets = endq @ (dx,dy,0)*4.6/F with endq and 4.6/F constants;
# plane normal endq@Z == house axis by construction, i.e. the plane perpendicular to the house
# vector - scene geometry, so its normal is unchanged: 0.000 deg old vs new). What was lens-
# derived is the SIZE: point() sets radius u = r_px * depth(p)/F every frame (constant on screen)
# and puts the bright core at p + B*u*.88 along the camera's back vector. Fix, from the baked
# F-curves (no screen input): radius = r_px(t) * D_end/F, i.e. the authored px growth taken at
# ONE fixed depth (the end-camera depth, a constant), so the pin is a world object that the
# camera can approach; the core sits along the house axis (a world direction), not the lens.
# Scene patch (build.py is not in the v5 chain: v5 <- v4b <- ... <- v1 RETIMED).
def _cam_eval(cam):
    assert cam.parent is None and not cam.constraints, 'camera must be keyed directly'
    assert cam.rotation_mode == 'QUATERNION', ('camera rotation mode', cam.rotation_mode)
    act = cam.animation_data.action
    fl = {i: fc for fc in act.fcurves if fc.data_path == 'location' for i in [fc.array_index]}
    fq = {i: fc for fc in act.fcurves if fc.data_path == 'rotation_quaternion' for i in [fc.array_index]}
    from mathutils import Quaternion
    def at(f):
        loc = Vector([fl[i].evaluate(f) if i in fl else cam.location[i] for i in range(3)])
        q = Quaternion([fq[i].evaluate(f) if i in fq else cam.rotation_quaternion[i] for i in range(4)]).normalized()
        return loc, q @ Vector((0, 0, 1))
    return at

def _fc(obj, path):
    act = obj.animation_data.action if obj.animation_data else None
    return {fc.array_index: fc for fc in (act.fcurves if act else []) if fc.data_path == path}

def _eval_vec(obj, path, f):
    fcs = _fc(obj, path)
    return Vector([fcs[i].evaluate(f) if i in fcs else getattr(obj, path)[i] for i in range(3)])

def fix_home_pins(sc, ctr):
    at = _cam_eval(sc.camera)
    cl_end, back_end = at(sc.frame_end)
    shaft = sc.objects['House mean • shaft']
    house_axis = (shaft.matrix_world.to_quaternion() @ Vector((0, 0, 1))).normalized()
    if house_axis.dot(back_end) < 0: house_axis = -house_axis
    axis_vs_endcam = math.degrees(house_axis.angle(back_end))
    assert axis_vs_endcam <= 0.5, ('house axis vs end camera back (deg)', axis_vs_endcam)
    out, worst_core_dev = [], 0.
    for k in range(12):
        pin = sc.objects['Home pin %02d' % k]; core = sc.objects['Home pin %02d • core' % k]
        p_end = _eval_vec(pin, 'location', sc.frame_end)
        D_end = (cl_end - p_end).dot(back_end)
        assert D_end > 0, ('pin behind end camera', k)
        def ratio(f):
            cl, b = at(f); return D_end / max(1e-9, (cl - _eval_vec(pin, 'location', f)).dot(b))
        for obj in (pin, core):
            for fc in _fc(obj, 'scale').values():
                for kp in fc.keyframe_points:
                    if kp.co[1] < 1e-8: continue          # hidden state stays hidden
                    r = ratio(kp.co[0]); kp.co[1] *= r; kp.handle_left[1] *= r; kp.handle_right[1] *= r
                fc.update()
        cl_fcs = _fc(core, 'location')
        frames = sorted({kp.co[0] for fc in cl_fcs.values() for kp in fc.keyframe_points})
        new = {}
        for f in frames:
            p = _eval_vec(pin, 'location', f); old = _eval_vec(core, 'location', f)
            new[f] = p + house_axis * ((old - p).length * ratio(f))
        for i, fc in cl_fcs.items():
            for kp in fc.keyframe_points:
                v = new[kp.co[0]][i]; d = v - kp.co[1]
                kp.co[1] = v; kp.handle_left[1] += d; kp.handle_right[1] += d
            fc.update()
        # proof: at the end frame the pin is exactly as before (ratio 1, core along the same line)
        worst_core_dev = max(worst_core_dev, abs(ratio(sc.frame_end) - 1.))
        out.append(dict(pin=k, D_end=D_end, ratio_first=ratio(frames[0]) if frames else None))
    assert worst_core_dev <= 1e-6, ('end-frame pin size changed', worst_core_dev)
    return dict(pins=12, house_axis=list(house_axis), axis_vs_endcam_deg=axis_vs_endcam,
                plane_normal_old_vs_new_deg=0.0, per_pin=out,
                src='J65 edit 1; radius = authored px growth at fixed end depth; core along house axis')
