"""Unit 5 v8 ONE apply session (Hadi 22:53 method): all remaining fixes in one Blender run.
Memory-lean: sparse keys (only where values change), no per-frame dicts kept.
FA-J3 d4 + shafts/heads/hearth/arcs/dashes, J4 hubs/grid roots, J5 camera, J7 hearth size,
J9 holds orbit, J10 tray photo fade. J6 grid windows already applied (slim.py)."""
import bpy, json, sys, math, resource
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import film_frame as FF
from mathutils import Vector, Matrix, Quaternion
bpy.context.preferences.edit.use_global_undo = False
sc = bpy.context.scene
O = Vector((3.7927, 2.2242, 1.0270))
D4 = Vector((-1, -1, 1)).normalized()
FAR_OLD = Vector((3.7926, 3.2373, 0.8848))
FAR = O - D4 * 1.023
NAMES = ['canoe','kayak','longship','coracle','runabout','speedboat','galleon','yacht','hovercraft','houseboat','cutter','carrack','trireme']
def rss(tag): print('RSS', tag, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, 'MB')
rss('load')

_FC = {}
def fcurves(o):
    if o.name not in _FC:
        ad = o.animation_data
        _FC[o.name] = {(c.data_path, c.array_index): c for c in ad.action.fcurves} if ad and ad.action else {}
    return _FC[o.name]

def world_at(o, f, cache={}):
    if f not in cache:
        cache.clear(); cache[f] = {}
    if o.name in cache[f]:
        return cache[f][o.name]
    fc = fcurves(o)
    def val(path, n, cur):
        return [fc[(path, i)].evaluate(f) if (path, i) in fc else cur[i] for i in range(n)]
    loc = Vector(val('location', 3, o.location)); scl = Vector(val('scale', 3, o.scale))
    if o.rotation_mode == 'QUATERNION':
        R = Quaternion(val('rotation_quaternion', 4, o.rotation_quaternion)).normalized().to_matrix()
    else:
        from mathutils import Euler
        R = Euler(val('rotation_euler', 3, o.rotation_euler), o.rotation_mode).to_matrix()
    M = Matrix.LocRotScale(loc, R, scl)
    if o.parent:
        M = world_at(o.parent, f, cache) @ o.matrix_parent_inverse @ M
    cache[f][o.name] = M
    return M

def set_keys(o, path, values):
    ad = o.animation_data or o.animation_data_create()
    if not ad.action:
        ad.action = bpy.data.actions.new(o.name + 'Action')
    act = ad.action
    n = len(next(iter(values.values())))
    for i in range(n):
        fc = act.fcurves.find(path, index=i)
        if fc: act.fcurves.remove(fc)
        fc = act.fcurves.new(path, index=i)
        fs = sorted(values); fc.keyframe_points.add(len(fs))
        co = []
        for f in fs: co += [float(f), float(values[f][i])]
        fc.keyframe_points.foreach_set('co', co)
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'; kp.handle_left = kp.handle_right = kp.co
        fc.update()

def sparse(vals, tol=1e-7):
    """vals {frame: tuple} -> keep frame 1, last, and frames where the value changes."""
    fs = sorted(vals); out = {fs[0]: vals[fs[0]]}; prev = vals[fs[0]]
    for f in fs[1:-1]:
        if max(abs(a - b) for a, b in zip(vals[f], prev)) > tol:
            out[f] = vals[f]; prev = vals[f]
    out[fs[-1]] = vals[fs[-1]]
    return out

def rod_keys(o, spans):
    inv = o.parent.matrix_world.inverted() @ o.matrix_parent_inverse.inverted() if o.parent else Matrix.Identity(4)
    loc, quat, scl = {}, {}, {}
    for f, (a, b, r) in spans.items():
        a, b = inv @ a, inv @ b
        d = b - a; L = d.length
        q = d.normalized().to_track_quat('Z', 'Y') if L > 1e-9 else Quaternion()
        loc[f] = tuple(a); quat[f] = (q.w, q.x, q.y, q.z); scl[f] = (r, r, L)
    o.rotation_mode = 'QUATERNION'
    set_keys(o, 'location', sparse(loc)); set_keys(o, 'rotation_quaternion', sparse(quat, 1e-6)); set_keys(o, 'scale', sparse(scl))

FR = range(1, 3237)
# ---- U5-APPLY: lean grids (structure fix) + J4 hubs; verify against the baked objects, then remove them
exec(open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/fix-v8/lean_grids.py').read())
WIN = {'Origin grid': [(186, 879), (1744, 2224), (2972, 3236)], 'Common grid': [(880, 1743), (2225, 2971)]}
REPORT = {}
for g, hn, hnew, hold in (('Origin grid', 'local', O, O), ('Common grid', 'distant', FAR, FAR_OLD)):
    d = lean_grid(g, hn, hnew, hold, WIN[g])
    smax = max(v[0] for v in d['sc_keys'].values())
    def S_at(f, sk=d['sc_keys']):
        fs = sorted(sk)
        for a_, b_ in zip(fs, fs[1:]):
            if a_ <= f <= b_: return sk[a_][0] + (sk[b_][0] - sk[a_][0]) * (f - a_) / max(1, b_ - a_)
        return sk[fs[-1]][0]
    frames = [f for (wa, wb) in WIN[g] for f in range(wa + 1, wb + 1, 23) if S_at(f) > 0 and abs(S_at(f) - S_at(f - 1)) <= 1e-6 * S_at(f)]
    v = lean_verify(g, frames)
    v['grown_frames_only'] = True
    print('LEAN VERIFY', g, v, 'segs', d['nseg'], 'verts', d['nverts'], 'old half-width range', d['halfs'], 'Lref', d['Lref'], flush=True)
    assert v['worst_alpha'] <= 0.01, ('alpha envelope differs', g, v)
    assert v['worst_pos_u'] <= 1e-4, ('lean positions differ', g, v)
    assert v['frames'] >= 10, ('too few settled frames to verify', g, v)
    REPORT[g] = dict(verify=v, nseg=d['nseg'], nverts=d['nverts'], half_width_old=d['halfs'], Lref=d['Lref'], fref=d['fref'])
for g in ('Origin grid', 'Common grid'):
    REPORT[g]['commit'] = lean_commit(g)
bpy.context.view_layer.update()
rss('lean'); print('LEAN GRIDS DONE', json.dumps(REPORT, default=str), flush=True)
json.dump(REPORT, open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/fix-v8/lean_report.json', 'w'), indent=1, default=str)

# ---- J3/J4 shafts + heads (tips fixed, tail on new O..FAR line)
tips = {}
for k in NAMES:
    sh, hd = bpy.data.objects['Shaft | ' + k], bpy.data.objects['Head | ' + k]
    spans, hspans = {}, {}
    for f in FR:
        ms, mh = world_at(sh, f), world_at(hd, f)
        tail = ms.translation.copy()
        tip = mh.translation + mh.col[2].xyz
        u = max(0.0, min(1.0, (tail - O).dot(FAR_OLD - O) / (FAR_OLD - O).length_squared))
        nt = O.lerp(FAR, u)
        axis = (tip - nt).normalized() if (tip - nt).length > 1e-9 else Vector((0, 0, 1))
        neck = tip - axis * mh.to_scale().z
        spans[f] = (nt, neck, ms.to_scale().x)
        hspans[f] = (neck, tip, mh.to_scale().x)
        if f == 3236: tips[k] = tip.copy()
    rod_keys(sh, spans); rod_keys(hd, hspans)
rss('shafts'); print('J3/J4 shafts+heads done')
# ---- J3/J7 hearth
hearth = bpy.data.objects['Distant | hearth']; heart = bpy.data.objects['Distant | hearth | heart']
inv = hearth.parent.matrix_world.inverted() @ hearth.matrix_parent_inverse.inverted()
loc, scl = {}, {}
for f in FR:
    p = world_at(hearth, f).translation.copy()
    u = max(0.0, min(1.0, (p - O).dot(FAR_OLD - O) / (FAR_OLD - O).length_squared))
    loc[f] = tuple(inv @ O.lerp(FAR, u))
    scl[f] = (0.0016,) * 3 if world_at(hearth, f).to_scale().x > 0 else (0.0,) * 3
set_keys(hearth, 'location', sparse(loc)); set_keys(heart, 'location', sparse(loc))
set_keys(hearth, 'scale', sparse(scl)); set_keys(heart, 'scale', sparse({f: tuple(v * .52 for v in s) for f, s in scl.items()}))
print('J3/J7 hearth done')
# ---- J3 bend arcs (static geometry, scale keys kept sparse)
def tangent_arc(joint, incoming, outgoing, d):
    u, v = incoming, outgoing
    sn = u.cross(v).length; cs = max(-1., min(1., u.dot(v)))
    a, b = joint - d * u, joint + d * v
    yield a
    if sn < 1e-5:
        for i in range(1, 32): yield a.lerp(b, i / 32)
    else:
        ang = math.atan2(sn, cs); side = u.cross(v).cross(u).normalized()
        r = d * (1 + cs) / sn if cs >= 0 else d * sn / (1 - cs)
        for i in range(1, 32):
            q = i * ang / 32
            yield a + u * (r * math.sin(q)) + side * (2 * r * math.sin(q / 2) ** 2)
    yield b
for k in NAMES:
    tip = tips[k]
    d = (O - world_at(bpy.data.objects['Arc | %s 0' % k], 1800).translation).length
    pts = list(tangent_arc(O, D4, (tip - O).normalized(), d))
    for i in range(33):
        o = bpy.data.objects['Arc | %s %d' % (k, i)]
        a, b = (pts[i], pts[i + 1]) if i < 32 else (pts[32], tip)
        radii = {f: world_at(o, f).to_scale().x for f in FR}
        rod_keys(o, {f: (a, b, radii[f]) for f in FR})
rss('arcs'); print('J3 arcs done')
# ---- J3 dashes (static geometry)
for k in NAMES:
    tip = tips[k]
    for i in range(14):
        o = bpy.data.objects['Dash | %s | %02d' % (k, i)]
        m = world_at(o, 1800); a_old = m.translation.copy(); seg = m.col[2].xyz
        t0 = (a_old - FAR_OLD).dot(tip - FAR_OLD) / (tip - FAR_OLD).length_squared
        t1 = t0 + seg.length / (tip - FAR_OLD).length
        radii = {f: world_at(o, f).to_scale().x for f in FR}
        rod_keys(o, {f: (FAR.lerp(tip, t0), FAR.lerp(tip, t1), radii[f]) for f in FR})
rss('dashes'); print('J3 dashes done')
# ---- J5/J9 camera: positions kept, aim at world objects, up = world Z; holds orbit
cam = sc.camera
MEAN = sum(tips.values(), Vector()) / len(tips)
old_pos = {f: world_at(cam, f).translation.copy() for f in FR}
old_fwd = {f: (-world_at(cam, f).col[2].xyz).normalized() for f in FR}
def target_at(f):
    return O
pos = dict(old_pos); holds = []; f = 1
while f <= 3236:
    g = f
    while g < 3236 and (old_pos[g + 1] - old_pos[f]).length < 1e-6: g += 1
    if g - f >= 20: holds.append((f, g))
    f = g + 1
fwd = dict(old_fwd)
for a, b in holds:
    hub = O if (a < 880 or 1744 <= a < 2225 or a >= 2972) else FAR
    for f in range(a, b + 1):
        t = (f - a) / max(1, b - a)
        ang = math.radians(3.0) * (t * t * (3 - 2 * t) - .5)
        R = Matrix.Rotation(ang, 3, 'Z')
        pos[f] = hub + R @ (old_pos[f] - hub)
        fwd[f] = (R @ old_fwd[f]).normalized()
for f in range(2972, 3237):          # look-back: aim at O, eased in over 30 f from the existing aim
    t = min(1.0, (f - 2972) / 30.0); e = t * t * (3 - 2 * t)
    fwd[f] = fwd[f].lerp((O - pos[f]).normalized(), e).normalized()
for _ in range(2):
    sm = dict(pos)
    for f in range(2973, 3236):
        sm[f] = (pos[f - 1] + pos[f] * 2 + pos[f + 1]) / 4
    pos.update(sm)
def aim(p, fwd):
    fwd = fwd.normalized()
    right = fwd.cross(Vector((0, 0, 1)))
    if right.length < 1e-6: right = Vector((1, 0, 0))
    right.normalize(); up = right.cross(fwd).normalized()
    return Matrix((right, up, -fwd)).transposed().to_quaternion()
inv = cam.parent.matrix_world.inverted() @ cam.matrix_parent_inverse.inverted()
loc, rot, prev = {}, {}, None
for f in FR:
    q = aim(pos[f], fwd[f])
    if prev is not None and q.dot(prev) < 0: q = Quaternion((-q.w, -q.x, -q.y, -q.z))
    prev = q
    loc[f] = tuple(inv @ pos[f])
    qq = inv.to_quaternion() @ q
    rot[f] = (qq.w, qq.x, qq.y, qq.z)
cam.rotation_mode = 'QUATERNION'
set_keys(cam, 'location', sparse(loc, 1e-6)); set_keys(cam, 'rotation_quaternion', sparse(rot, 1e-6))
rss('camera'); print('J5/J9 camera done, holds', holds)
# ---- J10 tray photo fades under the world fan f186-216
for o in [o for o in bpy.data.objects if o.name.startswith('Memory 01')]:
    fc = fcurves(o).get(('color', 3))
    if not fc: continue
    pts = {int(k.co[0]): k.co[1] for k in fc.keyframe_points}
    for f in range(186, 217): pts[f] = fc.evaluate(f) * max(0.0, 1 - (f - 186) / 30.0)
    pts[334] = 0.0
    act = o.animation_data.action
    old = act.fcurves.find('color', index=3)
    if old: act.fcurves.remove(old)
    nf = act.fcurves.new('color', index=3)
    fs = sorted(pts); nf.keyframe_points.add(len(fs))
    co = []
    for f in fs: co += [float(f), float(pts[f])]
    nf.keyframe_points.foreach_set('co', co)
    for kp in nf.keyframe_points:
        kp.interpolation = 'LINEAR'; kp.handle_left = kp.handle_right = kp.co
    nf.update()
print('J10 photo fade done')
rss('end')
bpy.ops.wm.save_as_mainfile(filepath='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project/Direction-05-Ravi-v8b.blend', compress=True)
print('APPLY SESSION SAVED v8b')
