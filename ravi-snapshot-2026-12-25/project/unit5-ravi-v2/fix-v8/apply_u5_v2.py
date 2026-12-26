"""U5-APPLY v2 (Dec 24, 2026 ~23:40): ONE Blender session, partial load, constraint/parent method.

Changes vs apply_u5.py (method review REV-METHOD.md + Hadi 23:22):
- No full open of v8 (4.5 GB). Fresh factory scene; append only the non-grid, non-dash objects
  (bpy.data.libraries.load, link=False). Baked grid segments ('Origin grid*', 'Common grid*'), per-frame
  dash rods ('Dash | <boat> | NN') and the 60 'Landed axis' rods are never loaded = deleted with their
  actions. Their snapshot is old_grids_snapshot.jsonl.gz (pure-python, from v8, which stays on disk).
- NO grid and NO dash is built here (researched grid asset + GN dashes are inserted later).
- RD-J4J12 (Stretch To method, docs.blender.org/manual/en/4.3/animation/constraints/tracking/stretch_to.html):
  per boat a 'Tail | k' empty parented to Hub|local with a Copy Location(Hub|distant) whose influence is
  keyed sparsely (0 = tail on O, 1 = tail on FAR); the shaft is parented to its Tail (tail on the hub by
  construction) and has Stretch To -> the head's 'neck' vertex group. The head has its origin at the tip,
  is parented to a 'Tip | k' empty (sparse location keys) and Damped Track (-Z) to the Tail.
- RD-J5J9 (Track To method, .../constraints/tracking/track_to.html): camera keeps its own location keys,
  rotation keys removed; Track To an 'Aim | camera' empty (sparse keys, up = world Z). Holds >= 20 f orbit
  3 deg via Child Of a 'Pivot | camera <hub>' empty at the hub (pivot rotation 2 keys, influence sparse).
- Hearth: parented to Hub|local + Copy Location(Hub|distant) influence keys (same as tails); heart child of hearth.
- Arcs: static transforms parented to Hub|local; existing scale F-curves kept, z values scaled by one factor.
- J10 photo fade: product with a linear fade, then sparsified (few keys).
"""
import bpy, json, sys, math, resource, time
from mathutils import Vector, Matrix, Quaternion, Euler
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import film_frame as FF
T0 = time.time()
ROOT = '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/'
V8 = ROOT + 'project/Direction-05-Ravi-v8.blend'
OUT = ROOT + 'project/Direction-05-Ravi-v8b.blend'
LOG = {}
def rss(tag):
    m = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    LOG.setdefault('rss_mb', {})[tag] = m; print('RSS', tag, m, 'MB', round(time.time() - T0, 1), 's', flush=True)
O = Vector((3.7927, 2.2242, 1.0270))
D4 = Vector((-1, -1, 1)).normalized()
FAR_OLD = Vector((3.792621374130249, 3.2372729778289795, 0.8847867250442505))  # MEASURED in v8 run 04:54Z: canoe tail f1101 exactly here (Common grid root, REV-BATCH1); the audit FAR (3.9355,2.8962,1.7850) is 0.973 away and is NOT where v8 tails sit
FAR = O - D4 * 1.023
NAMES = ['canoe','kayak','longship','coracle','runabout','speedboat','galleon','yacht','hovercraft','houseboat','cutter','carrack','trireme']
DROP = ('Origin grid', 'Common grid', 'Dash | ', 'Landed axis ')
FR = range(1, 3237)
LOCAL_WIN = [(186, 879), (1744, 2224), (2972, 3236)]
def in_local(f): return f < 880 or any(a <= f <= b for a, b in LOCAL_WIN)

# ------------------------------------------------------------------ 1. fresh scene + partial append
bpy.context.preferences.edit.use_global_undo = False
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
for d in (bpy.data.meshes, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.collections, bpy.data.worlds):
    for x in list(d): d.remove(x)
objs_meta = json.load(open(ROOT + 'fix-v8/objs.json'))
with bpy.data.libraries.load(V8, link=False) as (src, dst):
    keep = [n for n in src.objects if not n.startswith(DROP)]
    dropped = [n for n in src.objects if n.startswith(DROP)]
    dst.objects = keep
    dst.worlds = list(src.worlds)
LOG['appended'] = len(keep); LOG['not_loaded'] = len(dropped)
LOG['not_loaded_by_kind'] = {k: sum(1 for n in dropped if n.startswith(k)) for k in DROP}
rss('append')
sc = bpy.context.scene
sc.name = 'Scene'
cols = {}
for ob in [o for o in bpy.data.objects if o.library is None]:
    users = objs_meta.get(ob.name, {}).get('users') or ['Scene Collection']
    for cn in users:
        if cn == 'Scene Collection':
            sc.collection.objects.link(ob); continue
        if cn not in cols:
            cols[cn] = bpy.data.collections.get(cn) or bpy.data.collections.new(cn)
        if cols[cn].name not in sc.collection.children: pass
        cols[cn].objects.link(ob)
for cn in sorted(cols):
    if cols[cn].name not in [c.name for c in sc.collection.children]: sc.collection.children.link(cols[cn])
assert not [o.name for o in bpy.data.objects if o.name.startswith(DROP)], 'dropped object came in'
assert all(o.users_collection for o in bpy.data.objects), 'unlinked object'
# scene settings (read from v8 by the pure-python parser, see U5-APPLY notes)
r = sc.render
sc.render.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
r.fps, r.fps_base = 30, 1.0; sc.frame_start, sc.frame_end = 1, 3236; r.filepath = '//exports/frame-'
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.view_settings.exposure = 0.0; sc.view_settings.gamma = 1.0; sc.display_settings.display_device = 'sRGB'
sc.cycles.samples = 6; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24
sc['unit'] = 5; sc['preceding frames'] = 10125
sc['retime'] = '{"orig_frames": 3075, "pauses": [[821, 6], [1439, 4], [2832, 10]]}'
sc['arrow_standard'] = 'kit/arrows.py via generator hook, 14 arrows'
sc['arrow_world'] = 'A05 world-fixed arrow sizes'
sc['u5_land'] = 'Mean arrow shrink-into-tip exit f2972-3236 (<=30px); Tag rims behind porcelain'
sc['u5_apply_v2'] = 'Dec 24 2026: partial load of v8 without baked grids/dashes; RD-J4J12 + RD-J5J9 constraint method'
assert len(bpy.data.worlds) == 1, [w.name for w in bpy.data.worlds]
sc.world = bpy.data.worlds[0]
cam = bpy.data.objects['Camera • continuous']; sc.camera = cam
LOG['objects'] = len(bpy.data.objects); LOG['actions'] = len(bpy.data.actions)

# ------------------------------------------------------------------ helpers (read the OLD keys before changing anything)
def fcs(o):
    ad = o.animation_data
    return {(c.data_path, c.array_index): c for c in ad.action.fcurves} if ad and ad.action else {}
def world_at(o, f):
    fc = fcs(o)
    def val(path, n, cur): return [fc[(path, i)].evaluate(f) if (path, i) in fc else cur[i] for i in range(n)]
    loc = Vector(val('location', 3, o.location)); scl = Vector(val('scale', 3, o.scale))
    if o.rotation_mode == 'QUATERNION': R = Quaternion(val('rotation_quaternion', 4, o.rotation_quaternion)).normalized().to_matrix()
    else: R = Euler(val('rotation_euler', 3, o.rotation_euler), o.rotation_mode).to_matrix()
    M = Matrix.LocRotScale(loc, R, scl)
    if o.parent: M = world_at(o.parent, f) @ o.matrix_parent_inverse @ M
    return M
def put_keys(o, path, values, interp='LINEAR', data=None):
    """values {frame: tuple}; replaces that path's curves. interp may be a {frame: 'BEZIER'|'LINEAR'|'CONSTANT'}."""
    idb = data or o
    ad = idb.animation_data or idb.animation_data_create()
    if not ad.action: ad.action = bpy.data.actions.new(idb.name + 'Action')
    act = ad.action; fs = sorted(values); n = len(values[fs[0]])
    for i in range(n):
        old = act.fcurves.find(path, index=i)
        if old: act.fcurves.remove(old)
        c = act.fcurves.new(path, index=i); c.keyframe_points.add(len(fs))
        co = []
        for f in fs: co += [float(f), float(values[f][i])]
        c.keyframe_points.foreach_set('co', co)
        for kp in c.keyframe_points:
            it = interp.get(int(kp.co[0]), 'LINEAR') if isinstance(interp, dict) else interp
            kp.interpolation = it
            if it == 'BEZIER': kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
        c.update()
def drop_path(o, path):
    ad = o.animation_data
    if ad and ad.action:
        for c in [c for c in ad.action.fcurves if c.data_path == path]: ad.action.fcurves.remove(c)
def smooth(t): return t * t * (3 - 2 * t)
def fit_scalar(vals, tol):
    """vals {f: x}. Sparse keys: constant runs -> 2 keys (LINEAR), a monotone change between two flat runs that a
    smoothstep reproduces within tol -> 2 BEZIER keys (auto-clamped = smoothstep), else greedy linear keys."""
    fs = sorted(vals); keys = {}; interp = {}
    i = 0
    while i < len(fs):
        j = i
        while j + 1 < len(fs) and abs(vals[fs[j + 1]] - vals[fs[i]]) <= tol: j += 1
        keys[fs[i]] = vals[fs[i]]; keys[fs[j]] = vals[fs[j]]; interp[fs[i]] = interp[fs[j]] = 'LINEAR'
        if j + 1 >= len(fs): break
        # change run fs[j] .. fs[k] until the next flat run starts
        k = j + 1
        while k + 1 < len(fs) and abs(vals[fs[k + 1]] - vals[fs[k]]) > tol * 0.05: k += 1
        a, b = fs[j], fs[k]; va, vb = vals[a], vals[b]
        if b - a >= 2 and all(abs(va + (vb - va) * smooth((f - a) / (b - a)) - vals[f]) <= tol for f in range(a, b + 1)):
            keys[a] = va; keys[b] = vb; interp[a] = 'BEZIER'
        else:   # greedy linear
            s = a
            while s < b:
                e = s + 1
                while e + 1 <= b and all(abs(vals[s] + (vals[e + 1] - vals[s]) * (f - s) / (e + 1 - s) - vals[f]) <= tol for f in range(s, e + 2)): e += 1
                keys[s] = vals[s]; keys[e] = vals[e]; interp[s] = interp.get(s, 'LINEAR'); s = e
        i = k
    return keys, interp
def eval_check(vals, keys, interp):
    """simulate our key types to verify the fit (LINEAR / smoothstep BEZIER)."""
    fs = sorted(keys); worst = 0
    for f, v in vals.items():
        if f <= fs[0]: x = keys[fs[0]]
        elif f >= fs[-1]: x = keys[fs[-1]]
        else:
            for a, b in zip(fs, fs[1:]):
                if a <= f <= b: break
            t = (f - a) / (b - a); t = smooth(t) if interp.get(a) == 'BEZIER' else t
            x = keys[a] + (keys[b] - keys[a]) * t
        worst = max(worst, abs(x - v))
    return worst
def sparse_vec(vals, tol):
    fs = sorted(vals); out = {fs[0]: vals[fs[0]]}; s = fs[0]
    i = 1
    while i < len(fs):
        e = fs[i]
        ok = all((Vector(vals[s]).lerp(Vector(vals[e]), (f - s) / (e - s)) - Vector(vals[f])).length <= tol for f in range(s + 1, e))
        if not ok:
            out[fs[i - 1]] = vals[fs[i - 1]]; s = fs[i - 1]
        else: i += 1
    out[fs[-1]] = vals[fs[-1]]
    return out

hub_l = FF.hub('local', O, coll=cols.get('05  /  Local and distant origins'))
hub_d = FF.hub('distant', FAR, coll=cols.get('05  /  Local and distant origins'))
bpy.context.view_layer.update()

# ------------------------------------------------------------------ 2. read old per-frame data (fcurves, not depsgraph)
OLD = {}
for k in NAMES:
    sh, hd = bpy.data.objects['Shaft | ' + k], bpy.data.objects['Head | ' + k]
    rec = {}
    for f in FR:
        ms, mh = world_at(sh, f), world_at(hd, f)
        tail = ms.translation.copy(); tip = mh.translation + mh.col[2].xyz
        u = max(0.0, min(1.0, (tail - O).dot(FAR_OLD - O) / (FAR_OLD - O).length_squared))
        rec[f] = dict(tail=tail, u=u, tip=tip, hs=tuple(mh.to_scale()), r=ms.to_scale().x, L=ms.to_scale().z,
                      neck_old=mh.translation.copy())
    OLD[k] = rec
hearth = bpy.data.objects['Distant | hearth']; heart = bpy.data.objects['Distant | hearth | heart']
OLD_H = {f: (world_at(hearth, f).translation.copy(), world_at(hearth, f).to_scale().x) for f in FR}
OLD_CAM = {f: world_at(cam, f) for f in FR}
mean_sh = bpy.data.objects.get('Mean • shaft')
if mean_sh:
    LOG['mean_shaft_tail_old_sample'] = {f: [round(x, 4) for x in world_at(mean_sh, f).translation] for f in (2300, 2600, 2900, 3000, 3236)}
for k in NAMES:   # settled tails must sit on O or FAR_OLD, else the u-blend is wrong for this file
    for f in (441, 1101, 1500, 2500, 3236):
        t = OLD[k][f]['tail']; d = min((t - O).length, (t - FAR_OLD).length)
        assert d < 2e-3, ('settled tail not on a hub', k, f, list(t), d)
ff = bpy.data.objects.get('FILM_FRAME')
LOG['film_frame'] = [list(ff.location), list(ff.rotation_euler), list(ff.scale)] if ff else None
rss('read-old')

# ------------------------------------------------------------------ 3. RD-J4J12 shafts / heads
done_mesh = set(); SH = {}
for k in NAMES:
    sh, hd = bpy.data.objects['Shaft | ' + k], bpy.data.objects['Head | ' + k]
    rec = OLD[k]
    # Tail empty: parent Hub|local, Copy Location(Hub|distant) influence = u (sparse)
    tail = bpy.data.objects.new('Tail | ' + k, None); tail.empty_display_size = .01; tail.hide_render = True
    sh.users_collection[0].objects.link(tail)
    tail.parent = hub_l; tail.matrix_parent_inverse = Matrix.Identity(4); tail.location = (0, 0, 0)
    cl = tail.constraints.new('COPY_LOCATION'); cl.name = 'to distant hub'; cl.target = hub_d
    ukeys, uint = fit_scalar({f: rec[f]['u'] for f in FR}, 5e-6)  # tol tightened 05:02Z: 1e-4 left settled tails 1.43e-5 off hub
    LOG.setdefault('tail_u_fit_err', {})[k] = round(eval_check({f: rec[f]['u'] for f in FR}, ukeys, uint), 6)
    put_keys(tail, 'constraints["to distant hub"].influence', {f: (v,) for f, v in ukeys.items()}, interp=uint)
    LOG.setdefault('tail_keys', {})[k] = len(ukeys)
    # Tip empty: sparse tip keys
    tipo = bpy.data.objects.new('Tip | ' + k, None); tipo.empty_display_size = .005; tipo.hide_render = True
    sh.users_collection[0].objects.link(tipo)
    tk = sparse_vec({f: tuple(rec[f]['tip']) for f in FR}, 2e-5)
    put_keys(tipo, 'location', tk); LOG.setdefault('tip_keys', {})[k] = len(tk)
    # Head: mesh origin moved to the tip (+ 'neck' vertex group = base ring), parent Tip, Damped Track -Z to Tail
    me = hd.data = hd.data.copy(); me.name = 'Head mesh | ' + k   # own copy: the cone mesh may be shared
    zs = [v.co.z for v in me.vertices]
    assert abs(min(zs)) < 1e-5 and abs(max(zs) - 1) < 1e-5, ('head mesh not z0..1', k, min(zs), max(zs))
    if me.name not in done_mesh:
        for v in me.vertices: v.co.z -= 1.0
        done_mesh.add(me.name)
    vg = hd.vertex_groups.get('neck') or hd.vertex_groups.new(name='neck')
    vg.add([v.index for v in me.vertices if abs(v.co.z + 1.0) < 1e-5], 1.0, 'REPLACE')
    for child in [c for c in bpy.data.objects if c.parent == hd]:     # keep children's world placement (Arrow base)
        child.matrix_parent_inverse = Matrix.Translation((0, 0, -1)) @ child.matrix_parent_inverse
    for p in ('location', 'rotation_quaternion', 'rotation_euler'): drop_path(hd, p)
    hd.parent = tipo; hd.matrix_parent_inverse = Matrix.Identity(4); hd.location = (0, 0, 0)
    hd.rotation_mode = 'XYZ'; hd.rotation_euler = (0, 0, 0)
    hsk = sparse_vec({f: rec[f]['hs'] for f in FR}, 1e-7); put_keys(hd, 'scale', hsk)
    dt = hd.constraints.new('DAMPED_TRACK'); dt.target = tail; dt.track_axis = 'TRACK_NEGATIVE_Z'
    # Shaft: mesh length along +Y (Stretch To axis), parent Tail, Stretch To head 'neck'
    sme = sh.data = sh.data.copy(); sme.name = 'Shaft mesh | ' + k   # own copy: the rod mesh is shared with arcs/glow runs
    if sme.name not in done_mesh:
        zs = [v.co.z for v in sme.vertices]
        assert abs(min(zs)) < 1e-5 and abs(max(zs) - 1) < 1e-5, ('shaft mesh not z0..1', k)
        sme.transform(Matrix.Rotation(-math.pi / 2, 4, 'X')); done_mesh.add(sme.name)   # local Z -> local Y
    for p in ('location', 'rotation_quaternion', 'rotation_euler', 'scale'): drop_path(sh, p)
    sh.parent = tail; sh.matrix_parent_inverse = Matrix.Identity(4); sh.location = (0, 0, 0)
    sh.rotation_mode = 'XYZ'; sh.rotation_euler = (0, 0, 0)
    rk = sparse_vec({f: (rec[f]['r'], 1.0 if rec[f]['L'] > 0 else 0.0, rec[f]['r']) for f in FR}, 1e-7)
    put_keys(sh, 'scale', rk)
    st = sh.constraints.new('STRETCH_TO'); st.target = hd; st.subtarget = 'neck'
    st.rest_length = 1.0; st.volume = 'NO_VOLUME'; st.keep_axis = 'SWING_Y'; st.bulge = 1.0
    SH[k] = dict(tail=tail, tip=tipo)
rss('shafts')

# ------------------------------------------------------------------ 4. hearth (same method) + heart child
for p in ('location',): drop_path(hearth, p); drop_path(heart, p)
hearth.parent = hub_l; hearth.matrix_parent_inverse = Matrix.Identity(4); hearth.location = (0, 0, 0)
clh = hearth.constraints.new('COPY_LOCATION'); clh.name = 'to distant hub'; clh.target = hub_d
hu = {f: max(0.0, min(1.0, (OLD_H[f][0] - O).dot(FAR_OLD - O) / (FAR_OLD - O).length_squared)) for f in FR}
hk, hi = fit_scalar(hu, 5e-6); LOG['hearth_u_fit_err'] = round(eval_check(hu, hk, hi), 6); LOG['hearth_keys'] = len(hk)
put_keys(hearth, 'constraints["to distant hub"].influence', {f: (v,) for f, v in hk.items()}, interp=hi)
put_keys(hearth, 'scale', sparse_vec({f: ((0.0016,) * 3 if OLD_H[f][1] > 0 else (0.0,) * 3) for f in FR}, 1e-9))
drop_path(heart, 'scale'); heart.parent = hearth; heart.matrix_parent_inverse = Matrix.Identity(4)
heart.location = (0, 0, 0); heart.scale = (0.52, 0.52, 0.52)
LOG['hearth_off_line_max'] = round(max(((OLD_H[f][0] - O) - (FAR_OLD - O) * hu[f]).length for f in FR if OLD_H[f][1] > 0), 5)

# Mean shaft: static tail at FAR_OLD in v8 -> parent Hub|distant, tail on FAR by construction (scale/rotation keys kept)
if mean_sh:
    assert not fcs(mean_sh).get(('location', 0)), 'mean shaft has location keys'
    mean_sh.parent = hub_d; mean_sh.matrix_parent_inverse = Matrix.Identity(4); mean_sh.location = (0, 0, 0)
    LOG['mean_shaft'] = 'parented to Hub | distant; rotation keys kept (aim from old FAR, flag for review)'

# ------------------------------------------------------------------ 5. arcs: static geometry on Hub|local, scale z by one factor
def tangent_arc(joint, incoming, outgoing, d):
    u, v = incoming, outgoing
    sn = u.cross(v).length; cs = max(-1., min(1., u.dot(v)))
    a, b = joint - d * u, joint + d * v
    yield a
    if sn < 1e-5:
        for i in range(1, 32): yield a.lerp(b, i / 32)
    else:
        ang = math.atan2(sn, cs); side = u.cross(v).cross(u).normalized()
        rr = d * (1 + cs) / sn if cs >= 0 else d * sn / (1 - cs)
        for i in range(1, 32):
            q = i * ang / 32
            yield a + u * (rr * math.sin(q)) + side * (2 * rr * math.sin(q / 2) ** 2)
    yield b
arc_report = {}
for k in NAMES:
    tip = OLD[k][3236]['tip']
    a0 = bpy.data.objects['Arc | %s 0' % k]
    d = (O - world_at(a0, 1800).translation).length
    pts = list(tangent_arc(O, D4, (tip - O).normalized(), d))
    for i in range(33):
        o = bpy.data.objects['Arc | %s %d' % (k, i)]
        a, b = (pts[i], pts[i + 1]) if i < 32 else (pts[32], tip)
        fc = fcs(o); zc = fc.get(('scale', 2))
        zfull = max([kp.co[1] for kp in zc.keyframe_points] + [0.0]) if zc else o.scale.z
        L = (b - a).length; fac = L / zfull if zfull > 1e-12 else 0.0
        if zc and fac:
            for kp in zc.keyframe_points:
                kp.co[1] *= fac; kp.handle_left[1] *= fac; kp.handle_right[1] *= fac
            zc.update()
        for p in ('location', 'rotation_quaternion', 'rotation_euler'): drop_path(o, p)
        o.parent = hub_l; o.matrix_parent_inverse = hub_l.matrix_world.inverted()
        q = (b - a).normalized().to_track_quat('Z', 'Y') if L > 1e-9 else Quaternion()
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.location = a
        arc_report[o.name] = round(fac, 4)
LOG['arc_z_factor_range'] = [min(arc_report.values()), max(arc_report.values())]
rss('arcs')

# ------------------------------------------------------------------ 6. glow runs: move their existing keys onto the new FAR->tip line
for k in NAMES:
    g = bpy.data.objects.get('Glow run | ' + k)
    if not g: continue
    tip = OLD[k][3236]['tip']; fc = fcs(g)
    oldd = (tip - FAR_OLD); newd = (tip - FAR)
    def remap(p):
        t = (p - FAR_OLD).dot(oldd) / oldd.length_squared
        return FAR + newd * t, ((p - FAR_OLD) - oldd * t).length
    worst = 0
    if ('location', 0) in fc:
        xs = fc[('location', 0)]
        for idx in range(len(xs.keyframe_points)):
            p = Vector([fc[('location', i)].keyframe_points[idx].co[1] for i in range(3)])
            q, off = remap(p); worst = max(worst, off)
            for i in range(3):
                kp = fc[('location', i)].keyframe_points[idx]; dlt = q[i] - kp.co[1]
                kp.co[1] = q[i]; kp.handle_left[1] += dlt; kp.handle_right[1] += dlt
        for i in range(3): fc[('location', i)].update()
    g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = (-newd).normalized().to_track_quat('Z', 'Y') if (g.matrix_world.col[2].xyz.dot(oldd) < 0) else newd.normalized().to_track_quat('Z', 'Y')
    LOG.setdefault('glow_off_old_line_max', {})[k] = round(worst, 5)

# ------------------------------------------------------------------ 7. RD-J5J9 camera: Track To aim empty + pivot orbit
pos = {f: OLD_CAM[f].translation.copy() for f in FR}
fwd = {f: (-OLD_CAM[f].col[2].xyz).normalized() for f in FR}
holds = []; f = 1
while f <= 3236:
    g = f
    while g < 3236 and (pos[g + 1] - pos[f]).length < 1e-6: g += 1
    if g - f >= 20: holds.append((f, g))
    f = g + 1
LOG['holds'] = holds
def hub_of(f): return O if in_local(f) else FAR
aim_pts = {}
for f in FR:
    h = hub_of(f); dd = max(0.05, min(5.0, (h - pos[f]).dot(fwd[f])))
    aim_pts[f] = pos[f] + fwd[f] * dd
for f in range(2972, 3237):   # look-back: aim eases onto O over 30 f (FA-J5)
    t = smooth(min(1.0, (f - 2972) / 30.0)); aim_pts[f] = aim_pts[2972].lerp(O, t) if f < 3002 else O.copy()
def ang_err(f, p):
    a = (p - pos[f]).normalized(); b = (aim_pts[f] - pos[f]).normalized()
    return math.degrees(math.acos(max(-1.0, min(1.0, a.dot(b)))))
# greedy sparse aim keys: max 0.02 deg aim error, LINEAR between keys (look-back ease written as 2 BEZIER keys)
fs = [f for f in FR if f < 2972] ; ak = {}; s = fs[0]; i = 1
while i < len(fs):
    e = fs[i]
    if all(ang_err(f, aim_pts[s].lerp(aim_pts[e], (f - s) / (e - s))) <= 0.02 for f in range(s + 1, e)): i += 1
    else: ak[s] = aim_pts[s]; s = fs[i - 1]; ak[s] = aim_pts[s]
ak[fs[-1]] = aim_pts[fs[-1]]
ak[2972] = aim_pts[2972]; ak[3002] = O.copy(); ak[3236] = O.copy()
aint = {f: 'LINEAR' for f in ak}; aint[2972] = 'BEZIER'
aim = bpy.data.objects.new('Aim | camera', None); aim.empty_display_size = .02; aim.hide_render = True
cam.users_collection[0].objects.link(aim)
put_keys(aim, 'location', {f: tuple(p) for f, p in ak.items()}, interp=aint)
LOG['aim_keys'] = len(ak)
# camera: location keys unchanged; rotation keys removed; Track To with world-Z up
for p in ('rotation_quaternion', 'rotation_euler'): drop_path(cam, p)
cam.rotation_mode = 'XYZ'
# pivots: one per hub; each hold rotates the camera 3 deg about the vertical axis through the hold's hub
piv = {}
for nm, h in (('local', O), ('distant', FAR)):
    pv = bpy.data.objects.new('Pivot | camera ' + nm, None); pv.empty_display_size = .03; pv.hide_render = True
    cam.users_collection[0].objects.link(pv); pv.location = h; pv.rotation_mode = 'XYZ'; piv[nm] = pv
bpy.context.view_layer.update()
ORB = math.radians(3.0)
for nm in ('local', 'distant'):
    pv = piv[nm]; mine = [(a, b) for a, b in holds if (nm == 'local') == in_local(a)]
    co = cam.constraints.new('CHILD_OF'); co.name = 'orbit ' + nm; co.target = pv
    co.inverse_matrix = Matrix.Translation(pv.location).inverted()   # identity effect at pivot rotation 0
    rot = {1: (0.0,)}; infl = {1: (0.0,)}; rint = {1: 'CONSTANT'}; iint = {1: 'CONSTANT'}
    allh = sorted(holds)
    for a, b in mine:
        nxt = min([x for x, _ in allh if x > b] + [3237])
        rel = min(b + 30, nxt - 1, 3236)
        rot[a] = (0.0,); rot[b] = (ORB,); rint[a] = 'BEZIER'; rint[b] = 'CONSTANT'
        infl[a] = (1.0,); iint[a] = 'CONSTANT'
        if rel > b:
            infl[b] = (1.0,); iint[b] = 'BEZIER'; infl[rel] = (0.0,); iint[rel] = 'CONSTANT'
            if rel + 1 <= 3236: rot[rel + 1] = (0.0,); rint[rel + 1] = 'CONSTANT'
    put_keys(pv, 'rotation_euler', {f: (0.0, 0.0, v[0]) for f, v in rot.items()}, interp=rint)
    put_keys(cam, 'constraints["orbit %s"].influence' % nm, infl, interp=iint)
    LOG.setdefault('orbit_holds', {})[nm] = mine
tt = cam.constraints.new('TRACK_TO'); tt.target = aim; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'; tt.use_target_z = False
rss('camera')

# ------------------------------------------------------------------ 8. J10 tray photo fade (product with linear fade, sparse)
for o in [o for o in bpy.data.objects if o.name.startswith('Memory 01')]:
    c = fcs(o).get(('color', 3))
    if not c: continue
    vals = {f: c.evaluate(f) for f in FR}
    for f in range(186, 217): vals[f] *= max(0.0, 1 - (f - 186) / 30.0)
    for f in range(217, 3237): vals[f] = 0.0 if f <= 334 else vals[f]
    kk, ki = fit_scalar(vals, 1e-4)
    put_keys(o, 'color', {f: (o.color[0], o.color[1], o.color[2], v) for f, v in kk.items()}, interp=ki) if False else None
    ad = o.animation_data.action; ad.fcurves.remove(c)
    nc = ad.fcurves.new('color', index=3); fl = sorted(kk); nc.keyframe_points.add(len(fl))
    co = []
    for f in fl: co += [float(f), float(kk[f])]
    nc.keyframe_points.foreach_set('co', co)
    for kp in nc.keyframe_points:
        kp.interpolation = ki.get(int(kp.co[0]), 'LINEAR')
        if kp.interpolation == 'BEZIER': kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
    nc.update()
    LOG.setdefault('photo_fade_keys', {})[o.name] = [len(fl), round(eval_check(vals, kk, ki), 6)]

# ------------------------------------------------------------------ 9. verify through the depsgraph (constraints evaluated)
bpy.context.view_layer.update()
chk = {'tail_on_hub_max': 0, 'tail_vs_old_line_max': 0, 'neck_end_max': 0, 'tip_max': 0, 'shaft_dir_vs_head_deg': 0}
samples = sorted(set(list(range(1, 3237, 7)) + [186, 441, 879, 880, 990, 1743, 1744, 2224, 2225, 2971, 2972, 3236]))
for f in samples:
    sc.frame_set(f)
    for k in NAMES:
        rec = OLD[k][f]; sh = bpy.data.objects['Shaft | ' + k]; hd = bpy.data.objects['Head | ' + k]
        tl = sh.matrix_world.translation
        exp_tail = O.lerp(FAR, rec['u'])
        chk['tail_vs_old_line_max'] = max(chk['tail_vs_old_line_max'], (tl - exp_tail).length)
        if rec['u'] in (0.0, 1.0): chk['tail_on_hub_max'] = max(chk['tail_on_hub_max'], (tl - (O if rec['u'] == 0 else FAR)).length)
        if rec['r'] > 0 and hd.matrix_world.to_scale().z > 1e-6:
            end = sh.matrix_world @ Vector((0, 1, 0))
            neck = hd.matrix_world @ Vector((0, 0, -1))
            chk['neck_end_max'] = max(chk['neck_end_max'], (end - neck).length)
            chk['tip_max'] = max(chk['tip_max'], (hd.matrix_world.translation - rec['tip']).length)
            a1 = sh.matrix_world.col[1].xyz.normalized(); a2 = hd.matrix_world.col[2].xyz.normalized()
            chk['shaft_dir_vs_head_deg'] = max(chk['shaft_dir_vs_head_deg'], math.degrees(math.acos(max(-1, min(1, a1.dot(a2))))))
chk = {k: round(v, 7) for k, v in chk.items()}
# camera: up from world Z; aim error vs intended aim; position vs old outside holds
cmax = {'up_tilt_deg': 0, 'aim_err_deg': 0, 'pos_vs_old_outside_holds': 0}
inhold = set(f for a, b in holds for f in range(a, min(b + 31, 3237)))
for f in samples:
    sc.frame_set(f); M = cam.matrix_world
    side = M.col[0].xyz; cmax['up_tilt_deg'] = max(cmax['up_tilt_deg'], abs(math.degrees(math.asin(max(-1, min(1, side.normalized().z))))))
    cmax['aim_err_deg'] = max(cmax['aim_err_deg'], ang_err(f, M.translation - M.col[2].xyz) if False else math.degrees(math.acos(max(-1, min(1, (-M.col[2].xyz).normalized().dot((aim.matrix_world.translation - M.translation).normalized()))))))
    if f not in inhold: cmax['pos_vs_old_outside_holds'] = max(cmax['pos_vs_old_outside_holds'], (M.translation - pos[f]).length)
LOG['verify_shafts'] = chk; LOG['verify_camera'] = {k: round(v, 6) for k, v in cmax.items()}
print('VERIFY', json.dumps(LOG['verify_shafts']), json.dumps(LOG['verify_camera']), flush=True)
assert chk['tail_vs_old_line_max'] <= 2e-4, chk
assert chk['tail_on_hub_max'] <= 1e-5, chk
assert chk['neck_end_max'] <= 1e-4, chk
assert chk['tip_max'] <= 1e-4, chk
assert cmax['up_tilt_deg'] <= 0.01 and cmax['pos_vs_old_outside_holds'] <= 1e-5, cmax
# join poses
pose = {}
for f in (1, 3236):
    sc.frame_set(f)
    pose[f] = {'camera_location': [round(x, 6) for x in cam.matrix_world.translation],
               'camera_forward': [round(x, 6) for x in (-cam.matrix_world.col[2].xyz).normalized()],
               'camera_up': [round(x, 6) for x in cam.matrix_world.col[1].xyz.normalized()],
               'lens_mm': cam.data.lens, 'aim_target': [round(x, 6) for x in aim.matrix_world.translation]}
LOG['pose'] = pose
LOG['hubs'] = {'Hub | local': list(hub_l.matrix_world.translation), 'Hub | distant': list(hub_d.matrix_world.translation)}
sc.frame_set(1)
rss('verify')
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
LOG['saved'] = OUT; LOG['objects_saved'] = len(bpy.data.objects); LOG['actions_saved'] = len(bpy.data.actions)
json.dump(LOG, open(ROOT + 'fix-v8/apply_v2_report.json', 'w'), indent=1, default=str)
rss('saved'); print('APPLY V2 SAVED', OUT, flush=True)
