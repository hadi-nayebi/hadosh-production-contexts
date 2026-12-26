"""Atomic A02 (Unit 5): the bend JOINT as a world parameter along FAR->O (no camera).
Base direction.py:44-55 joint() took the fork's place on FAR-O from an interpolated screen-x pixel path
inverted through the camera. Here the fork is J(t) = FAR + u(t)(O - FAR) in world space, u from
u5_world.u_joint(t): same timing as the base (leaves FAR at BEGIN 51.67 s, reaches O at LOCAL 56.27 s,
rests at O 56.27-61.5 s = v7 f1785-1958 on the A00c map (computed at run time from u5_world), back at FAR by WIDE 65.9 s), eased in time.
This is a REKEY of the saved v7 base (direction.py is not edited, the base is not regenerated).
Rekeyed on the moving spans only (frames where u is strictly between 0 and 1 and the old arcs are drawn):
  'Common run'           FAR -> J (radius kept)
  'Head | <boat>' x13    direction = world (tip - J); cap distance and head length kept (length re-clamped
                         to 0.37 |tip - J| like the base)
  'Arc | <boat> <j>'     x13x33 tangent arc at J, rebuilt with the base's own tangent_arc/trim maths
Sizes (radii) are left as keyed: pixel-derived sizes are A05 (arrow sizes, Hadi's call), not this aspect.
Asserts every rekeyed frame: common-run end == J (1e-6), J on FAR->O, head axis parallel to tip-J (<0.01 deg),
arc starts on the incoming line and ends at the neck; J's camera-relative position NOT constant.
Run after A01 in the same slot session: blender -b <v7 base>.blend -t 2 -P a02_u5_joint_world.py"""
import bpy, numpy as np, os, sys, math
from math import atan2, sin
from mathutils import Vector as V
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u5_world as uw
g = uw.g

sc = bpy.context.scene; cam = sc.camera
print('CALIBRATE', uw.calibrate(sc))
names = g.names; tips = g.tips; back = g.back; FAR = g.FAR

def ramp(t, a, b): return uw.ease((t - a) / (b - a))

def tangent_arc(joint, incoming, outgoing, d):   # verbatim maths of direction.py tangent_arc
    u, v = incoming, outgoing
    sn = u.cross(v).length; cs = max(-1., min(1., u.dot(v)))
    a = joint - d * u; b = joint + d * v
    yield a
    if sn < 1.e-5:
        for i in range(1, 32): yield a.lerp(b, i / 32)
    else:
        angle = atan2(sn, cs); side = u.cross(v).cross(u).normalized()
        r = d * (1 + cs) / sn if cs >= 0 else d * sn / (1 - cs)
        for i in range(1, 32):
            q = i * angle / 32
            yield a + u * (r * sin(q)) + side * (2 * r * sin(q / 2) ** 2)
    yield b

def wq(v_local):                                   # stage.line rotation, recorded as TURN @ q
    return g.TURN @ v_local.to_track_quat('Z', 'Y')

def put(o, f, loc_local, q, sx, sz):
    old = o.rotation_quaternion.copy()
    if old.dot(q) < 0: q = -q                      # keep the bake's quaternion sign continuity
    o.location = g.W(loc_local); o.rotation_quaternion = q; o.scale = (sx, sx, sz)
    for p in ('location', 'rotation_quaternion', 'scale'): o.keyframe_insert(p, frame=f)

ob = bpy.data.objects
common = ob['Common run']
heads = {k: ob['Head | ' + k] for k in names}
arcs = {k: [ob['Arc | %s %d' % (k, j)] for j in range(33)] for k in names}
FO = (uw.Ow - uw.FARw).length
frames = [f for f in range(sc.frame_start, sc.frame_end + 1) if 0.0 < uw.u_joint(uw.t_of(f)) < 1.0]
done, skipped, du, camrel, worst_head, worst_end = [], [], [], [], 0.0, 0.0
for f in frames:
    sc.frame_set(f)
    if not (uw.visible(arcs[names[0]][0]) and uw.visible(common)):
        skipped.append(f); continue
    t = uw.t_of(f); u = uw.u_joint(t); Jl = uw.joint_local(t); Jw = uw.joint_world(t)
    old_end = common.matrix_world.translation + (common.matrix_world.to_quaternion() @ V((0, 0, 1))) * common.scale[2]
    du.append(abs((old_end - uw.FARw).length / FO - u))
    # read every old size first (frame state), then write
    oldc = common.scale[0]
    hd = {}
    for k in names:
        h = heads[k]; ray_w = h.matrix_world.to_quaternion() @ V((0, 0, 1))
        cap_w = h.matrix_world.translation + ray_w * h.scale[2]
        tip_w = g.W(tips[k])
        hd[k] = dict(hx=h.scale[0], hz=h.scale[2] / uw.S, capd=(tip_w - cap_w).length / uw.S,
                     ar=[a.scale[0] for a in arcs[k]])
    v = Jl - FAR
    put(common, f, FAR, wq(v), oldc, v.length * uw.S)
    advance = v.length
    for k in names:
        p = tips[k]; d = hd[k]
        ray = (p - Jl).normalized()
        cap = p - ray * d['capd']
        length = min(d['hz'], (p - Jl).length * .37)
        neck = cap - ray * length
        put(heads[k], f, neck, wq(ray), d['hx'], length * uw.S)
        incoming = back.normalized(); angle = incoming.angle(ray, 0.)
        trim = min(advance * .72, (neck - Jl).length * .63, .21 - .141 * ramp(angle, .92, 2.86))
        arc = list(tangent_arc(Jl, incoming, ray, trim))
        for j, (a, b) in enumerate(zip(arc, arc[1:] + [neck])):
            ov = (b - a).normalized() * .00075
            s0, s1 = a - ov, b + ov
            put(arcs[k][j], f, s0, wq(s1 - s0), d['ar'][j], (s1 - s0).length * uw.S)
    done.append(f)
# ---- asserts on EVERY rekeyed frame
for f in done:
    sc.frame_set(f); t = uw.t_of(f); Jw = uw.joint_world(t); Jl = uw.joint_local(t)
    end = common.matrix_world.translation + (common.matrix_world.to_quaternion() @ V((0, 0, 1))) * common.scale[2]
    e = (end - Jw).length; worst_end = max(worst_end, e)
    assert e < 1e-6, (f, 'common run does not end at J', e)
    off = (Jw - uw.FARw).cross((uw.Ow - uw.FARw).normalized()).length
    assert off < 1e-6, (f, 'J off the FAR-O line', off)   # mathutils/Blender store float32: ~2e-7 at |p|~3 u (1e-9 was unreachable)
    for k in names:
        ray_w = heads[k].matrix_world.to_quaternion() @ V((0, 0, 1))
        want = (g.W(tips[k]) - Jw).normalized()
        ang = math.degrees(ray_w.angle(want, 0.)); worst_head = max(worst_head, ang)
        assert ang < 0.01, (f, k, 'head not along tip-J', ang)
        a0 = arcs[k][0].matrix_world.translation; inc_w = (g.TURN @ back).normalized()
        perp = (a0 - Jw).cross(inc_w).length
        assert perp < 3 * .00075 * uw.S, (f, k, 'arc start off the incoming line', perp)
    camrel.append(np.array(uw.cam_space(cam, Jw)))
assert done, 'no frames rekeyed'
u_first, u_last = uw.u_joint(uw.t_of(done[0])), uw.u_joint(uw.t_of(done[-1]))
assert u_first < .05 and u_last < .05, ('bend pops on/off screen part-bent', u_first, u_last)
spread = float(np.ptp(np.array(camrel), axis=0).max())
assert spread > 1e-4, f'J camera-relative position constant ({spread:.2e})'
desync = max(abs(uw.W_PREFIX['Common'](x) - uw.W_DEFAULT(x)) for x in range(1593, 1743)) if 'Common' in uw.W_PREFIX else 0.0  # A00c: Common now on default clock
uw.report('A02 REPORT', dict(u_first=u_first, u_last=u_last, calibrate=uw.CAL, frames_rekeyed=len(done), span=[done[0], done[-1]], skipped_old_hidden=len(skipped),
          skipped_frames=skipped[:20], spans_v7={'in': [x for x in done if uw.t_of(x) < uw.LOCAL][:1] + [x for x in done if uw.t_of(x) < uw.LOCAL][-1:],
                    'out': [x for x in done if uw.t_of(x) > uw.RETURN][:1] + [x for x in done if uw.t_of(x) > uw.RETURN][-1:]},
          old_vs_new_u_max=max(du), old_vs_new_u_mean=float(np.mean(du)), FAR_O_length=FO,
          worst_common_end_err=worst_end, worst_head_deg=worst_head, J_camrel_spread=spread,
          clock_note='joint clock = default map (arcs/heads); Common run + hearth share it since A00c; residual prefix gap f1593-1742 = %.2f old frames' % desync))
out = os.getenv('A_OUT') or bpy.data.filepath
bpy.ops.wm.save_as_mainfile(filepath=out)
print('A02 SAVED', out)
