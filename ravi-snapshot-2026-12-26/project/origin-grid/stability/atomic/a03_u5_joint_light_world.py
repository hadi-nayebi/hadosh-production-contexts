"""Atomic A03 (Unit 5): the joint light() spheres -> world spheres at the A02 world joint.
direction.py:119-125 light() drew 'Distant | hearth' and its '| heart' at the projection of the fork but
0.81 units in front of the lens, radius x depth/F (constant pixels, no parallax). memory.py:235 is the
same pair in the memory part, which A01 anchors at FAR; A03 takes every frame from base t >= 33 s.
Here: location = J(t) = u5_world.joint_world(t) (= FAR when no bend, on FAR->O while bending, = O at rest),
same clock as A02. Radius = one fixed world radius per object x the base's own word pulses
(9.71 + 1.64 pulse(56.27, .70) + 1.48 pulse(58.40, .72)) / 9.71, a function of time only. The fixed radius
= old median on-screen radius (pulse removed) x median camera depth of J / F, so it matches the old pixel
size at the typical camera distance and then has real perspective.
Asserts every visible frame: location == J(t) (1e-6), on FAR->O, constant where J rests (FAR / O),
scale == R0 x pulse(t); camera-relative position NOT constant.
Run after A02 in the same slot session: blender -b <v7 base>.blend -t 2 -P a03_u5_joint_light_world.py"""
import bpy, numpy as np, os, sys, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import u5_world as uw

sc = bpy.context.scene; cam = sc.camera
print('CALIBRATE', uw.calibrate(sc))
NAMES = ['Distant | hearth', 'Distant | hearth | heart']
T_SPLIT = 33.0

def pulse(t, c, r): return uw.ease(1 - abs(t - c) / r)
def k_pulse(t): return (9.71 + 1.64 * pulse(t, 56.27, .70) + 1.48 * pulse(t, 58.40, .72)) / 9.71

frames_all = [f for f in range(sc.frame_start, sc.frame_end + 1) if uw.t_of(f) >= T_SPLIT]
rep = {}
for n in NAMES:
    o = bpy.data.objects.get(n); assert o, n
    frames, px0, dep = [], [], []
    for f in frames_all:
        sc.frame_set(f)
        if not uw.visible(o): continue
        t = uw.t_of(f); J = uw.joint_world(t)
        px0.append(o.scale[0] * uw.F_PX / uw.depth(cam, o.matrix_world.translation) / k_pulse(t))
        dep.append(uw.depth(cam, J)); frames.append(f)
    assert len(frames) > 2, (n, len(frames))
    assert min(dep) > 0, f'{n}: joint behind the camera on a visible frame'
    R0 = statistics.median(px0) * statistics.median(dep) / uw.F_PX
    for f in frames:
        t = uw.t_of(f); r = R0 * k_pulse(t)
        o.location = uw.joint_world(t); o.scale = (r, r, r)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    camrel, rest = [], {'FAR': [], 'O': []}
    FO = (uw.Ow - uw.FARw)
    for f in frames:                                         # EVERY visible frame
        sc.frame_set(f); t = uw.t_of(f); J = uw.joint_world(t); u = uw.u_joint(t)
        p = o.matrix_world.translation
        assert (p - J).length < 1e-6, (n, f, 'not at J', (p - J).length)
        assert (p - uw.FARw).cross(FO.normalized()).length < 1e-6, (n, f, 'off FAR->O')
        assert abs(o.scale[0] - R0 * k_pulse(t)) < 1e-9, (n, f, 'radius')
        if u == 0.0: rest['FAR'].append(np.array(p))
        if u == 1.0: rest['O'].append(np.array(p))
        camrel.append(np.array(uw.cam_space(cam, p)))
    for key, pts in rest.items():
        if pts: assert float(np.ptp(np.array(pts), axis=0).max()) < 1e-9, (n, key, 'rest position not constant')
    spread = float(np.ptp(np.array(camrel), axis=0).max())
    assert spread > 1e-4, f'{n}: camera-relative position constant ({spread:.2e})'
    px_new = [R0 * uw.F_PX / d for d in dep]
    rep[n] = dict(frames=[frames[0], frames[-1], len(frames)], world_radius_base=R0,
                  old_px_base_median=statistics.median(px0), old_px_base_range=[min(px0), max(px0)],
                  new_px_base_range=[min(px_new), max(px_new)], joint_depth_median=statistics.median(dep),
                  frames_at_FAR=len(rest['FAR']), frames_at_O=len(rest['O']), camrel_spread=spread)
uw.report('A03 REPORT', rep)
out = os.getenv('A_OUT') or bpy.data.filepath
bpy.ops.wm.save_as_mainfile(filepath=out)
print('A03 SAVED', out)
