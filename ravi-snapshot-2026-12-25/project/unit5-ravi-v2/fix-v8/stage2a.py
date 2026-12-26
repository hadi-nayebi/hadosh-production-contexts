"""Unit 5 v8 stage 2: FA-J3..J10, J18 on the re-framed scene (Direction-05-Ravi-v8.blend).
Every geometry edit is computed from the scene's own keys, in FILM_FRAME world space."""
import bpy, json, sys, math
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import film_frame as FF
from mathutils import Vector, Matrix, Quaternion
sc = bpy.context.scene
bpy.context.preferences.edit.use_global_undo = False
O = Vector((3.7927, 2.2242, 1.0270))                       # local origin, FILM_FRAME
D4 = Vector((-1, -1, 1)).normalized()                       # equal-angle fourth direction (option A)
DIST = 1.023                                                # present O..FAR distance, kept
FAR_OLD = Vector((3.7926, 3.2373, 0.8848))                  # re-framed old distant origin
FAR = O - D4 * DIST
NAMES = ['canoe','kayak','longship','coracle','runabout','speedboat','galleon','yacht','hovercraft','houseboat','cutter','carrack','trireme']
rep = {'O': list(O), 'FAR': list(FAR), 'FAR_old': list(FAR_OLD), 'd4': list(D4)}


_FC = {}
def fcurves(o):
    if o.name not in _FC:
        ad = o.animation_data
        _FC[o.name] = {(c.data_path, c.array_index): c for c in ad.action.fcurves} if ad and ad.action else {}
    return _FC[o.name]


def val(fc, path, n, cur, f):
    return [fc[(path, i)].evaluate(f) if (path, i) in fc else cur[i] for i in range(n)]


def world_at(o, f, cache={}):
    # cache holds ONE frame only
    """Object world matrix at frame f from fcurves (parents included), no frame_set."""
    if f not in cache:
        cache.clear(); cache[f] = {}
    if o.name in cache[f]:
        return cache[f][o.name]
    fc = fcurves(o)
    loc = Vector(val(fc, 'location', 3, o.location, f))
    scl = Vector(val(fc, 'scale', 3, o.scale, f))
    if o.rotation_mode == 'QUATERNION':
        R = Quaternion(val(fc, 'rotation_quaternion', 4, o.rotation_quaternion, f)).normalized().to_matrix()
    else:
        from mathutils import Euler
        R = Euler(val(fc, 'rotation_euler', 3, o.rotation_euler, f), o.rotation_mode).to_matrix()
    M = Matrix.LocRotScale(loc, R, scl)
    if o.parent:
        M = world_at(o.parent, f, cache) @ o.matrix_parent_inverse @ M
    cache[f][o.name] = M
    return M


def alpha_at(o, f):
    fc = fcurves(o)
    return fc[('color', 3)].evaluate(f) if ('color', 3) in fc else o.color[3]


def set_keys(o, path, values):
    """values: {frame: tuple}. Replace that channel's keys (parent-local space of the object)."""
    ad = o.animation_data or o.animation_data_create()
    if not ad.action:
        ad.action = bpy.data.actions.new(o.name + 'Action')
    act = ad.action
    n = len(next(iter(values.values())))
    for i in range(n):
        fc = act.fcurves.find(path, index=i)
        if fc: act.fcurves.remove(fc)
        fc = act.fcurves.new(path, index=i)
        fs = sorted(values)
        fc.keyframe_points.add(len(fs))
        co = []
        for f in fs: co += [float(f), float(values[f][i])]
        fc.keyframe_points.foreach_set('co', co)
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'; kp.handle_left = kp.handle_right = kp.co
        fc.update()


def rod_keys(o, spans):
    """spans: {frame: (a, b, radius)} in FILM_FRAME world -> parent-local location/quaternion/scale keys.
    Rod mesh runs z 0..1, xy radius 1. Parent chain must be static (FILM_FRAME)."""
    inv = o.parent.matrix_world.inverted() @ o.matrix_parent_inverse.inverted() if o.parent else Matrix.Identity(4)
    loc, quat, scl = {}, {}, {}
    for f, (a, b, r) in spans.items():
        a, b = inv @ a, inv @ b
        d = b - a; L = d.length
        q = d.normalized().to_track_quat('Z', 'Y') if L > 1e-9 else Quaternion()
        loc[f] = tuple(a); quat[f] = (q.w, q.x, q.y, q.z); scl[f] = (r, r, L)
    o.rotation_mode = 'QUATERNION'
    set_keys(o, 'location', loc); set_keys(o, 'rotation_quaternion', quat); set_keys(o, 'scale', scl)


def point_keys(o, pts):
    inv = o.parent.matrix_world.inverted() @ o.matrix_parent_inverse.inverted() if o.parent else Matrix.Identity(4)
    set_keys(o, 'location', {f: tuple(inv @ p) for f, p in pts.items()})


def scale_keys(o, vals):
    set_keys(o, 'scale', {f: (v, v, v) for f, v in vals.items()})


FRAMES = range(1, 3237)

# ---------------------------------------------------------------- FA-J3 + J4
# Shafts: tail slides O->FAR (keys), tip fixed. Recompute from old keys: keep the slide
# fraction and the tip, put the tail on the new O..FAR line, head on the new shaft axis.
tips, tails_old = {}, {}
for k in NAMES:
    sh, hd = bpy.data.objects['Shaft | ' + k], bpy.data.objects['Head | ' + k]
    spans, hspans = {}, {}
    for f in FRAMES:
        ms, mh = world_at(sh, f), world_at(hd, f)
        tail = ms.translation.copy(); neck = tail + ms.col[2].xyz
        tip = mh.translation + mh.col[2].xyz
        u = (tail - O).dot(FAR_OLD - O) / (FAR_OLD - O).length_squared
        u = max(0.0, min(1.0, u))
        new_tail = O.lerp(FAR, u)
        r = ms.to_scale().x
        # neck: keep head length, on the new axis
        hlen = mh.to_scale().z; hr = mh.to_scale().x
        axis = (tip - new_tail).normalized() if (tip - new_tail).length > 1e-9 else Vector((0, 0, 1))
        new_neck = tip - axis * hlen
        spans[f] = (new_tail, new_neck, r)
        hspans[f] = (new_neck, tip, hr)
        if f in (441, 1101, 3236):
            tips.setdefault(k, {})[f] = list(tip); tails_old.setdefault(k, {})[f] = list(tail)
    rod_keys(sh, spans); rod_keys(hd, hspans)
rep['tips'] = tips; rep['tails_old'] = tails_old
print('J3/J4 shafts+heads re-keyed')

# Hearth + heart: ride the same O..FAR slide; world-ratio radius (FA-J7)
# local arrow length = median tip distance from O at f441
lens = sorted((Vector(tips[k][441]) - O).length for k in NAMES)
med = lens[len(lens) // 2]
hearth = bpy.data.objects['Distant | hearth']; heart = bpy.data.objects['Distant | hearth | heart']
pts, radii = {}, {}
for f in FRAMES:
    p = world_at(hearth, f).translation.copy()
    u = max(0.0, min(1.0, (p - O).dot(FAR_OLD - O) / (FAR_OLD - O).length_squared))
    pts[f] = O.lerp(FAR, u)
    old_r = world_at(hearth, f).to_scale().x
    radii[f] = 0.0016 if old_r > 0 else 0.0          # the size it has at O, everywhere (5.8% of a local arrow)
point_keys(hearth, pts); point_keys(heart, pts)
scale_keys(hearth, radii); scale_keys(heart, {f: v * 0.52 for f, v in radii.items()})
rep['hearth_radius'] = 0.0016; rep['median_arrow_len'] = med
print('J3 hearth on new line, J7 radius 0.0016 = %.1f%% of median arrow' % (100 * .0016 / med))

# Bend arcs: tangent arc FAR -> joint O -> tip (direction.py tangent_arc), segment i of 33.
def tangent_arc(joint, incoming, outgoing, d):
    u, v = incoming, outgoing
    sn = u.cross(v).length; cs = max(-1., min(1., u.dot(v)))
    a, b = joint - d * u, joint + d * v
    yield a
    if sn < 1e-5:
        for i in range(1, 32):
            yield a.lerp(b, i / 32)
    else:
        ang = math.atan2(sn, cs); side = u.cross(v).cross(u).normalized()
        r = d * (1 + cs) / sn if cs >= 0 else d * sn / (1 - cs)
        for i in range(1, 32):
            q = i * ang / 32
            yield a + u * (r * math.sin(q)) + side * (2 * r * math.sin(q / 2) ** 2)
    yield b

arc_d = {}
for k in NAMES:
    tip = Vector(tips[k][3236])
    # fit d from the old arc at f1800: segment 0 start = joint - d*u_old
    o0 = bpy.data.objects['Arc | %s 0' % k]
    a0 = world_at(o0, 1800).translation
    u_old = (O - FAR_OLD).normalized()
    d = (O - a0).length
    arc_d[k] = d
    pts = list(tangent_arc(O, D4, (tip - O).normalized(), d))
    for i in range(33):
        o = bpy.data.objects['Arc | %s %d' % (k, i)]
        if i < 32:
            a, b = pts[i], pts[i + 1]
        else:
            a, b = pts[32], tip
        old = {}
        for f in FRAMES:
            old[f] = world_at(o, f).to_scale().x
        rod_keys(o, {f: (a, b, old[f]) for f in FRAMES})
rep['arc_d'] = arc_d
print('J3 bend arcs rebuilt, d', {k: round(v, 4) for k, v in list(arc_d.items())[:3]})

# Dashes: straight FAR->tip dashed line; keep each dash's fraction along the old line.
for k in NAMES:
    tip = Vector(tips[k][3236])
    for i in range(14):
        o = bpy.data.objects['Dash | %s | %02d' % (k, i)]
        a_old = world_at(o, 1800).translation
        seg_old = world_at(o, 1800).col[2].xyz
        t0 = (a_old - FAR_OLD).dot(tip - FAR_OLD) / (tip - FAR_OLD).length_squared
        t1 = t0 + seg_old.length / (tip - FAR_OLD).length
        r = world_at(o, 1800).to_scale().x
        a = FAR.lerp(tip, t0); b = FAR.lerp(tip, t1)
        old = {f: world_at(o, f).to_scale().x for f in FRAMES}
        rod_keys(o, {f: (a, b, old[f]) for f in FRAMES})
print('J3 dashes rebuilt')

# Glow runs + common run + mean arrow: anything whose old position sat on the FAR..O line
moved = []
for o in bpy.data.objects:
    if o.name.startswith(('Glow run', 'Common run', 'Light on common', 'Mean')) and o.type == 'MESH':
        moved.append(o.name)
rep['glow_mean_objects'] = moved
print('glow/mean objects', moved)

# Hubs to final places
FF.hub('local', location=tuple(O)); FF.hub('distant', location=tuple(FAR))
# Grid roots onto their Hubs (children keep their offsets)
for g, hub in (('Origin grid', O), ('Common grid', FAR)):
    for o in bpy.data.objects:
        if o.name.startswith(g + ' | line P') and o.parent and o.parent.name == 'FILM_FRAME':
            delta = hub - o.matrix_world.translation
            o.location = o.location + (o.parent.matrix_world.to_3x3().inverted() @ delta)
    bpy.context.view_layer.update()
    root = next(o for o in bpy.data.objects if o.name.startswith(g + ' | line Px'))
    print(g, 'root now', [round(x, 4) for x in root.matrix_world.translation], 'hub', list(hub))
json.dump(rep, open('/tmp/u5/stage2a.json', 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project/Direction-05-Ravi-v8.blend', compress=True)
print('SAVED stage2a')
